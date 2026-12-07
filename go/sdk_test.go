package sslmanage

import (
	"crypto/hmac"
	"crypto/md5"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"testing"
)

func computeExpectedHMAC(secretKey, method, uri string, body []byte, timestamp string) string {
	bodyMD5 := ""
	if len(body) > 0 {
		sum := md5.Sum(body)
		bodyMD5 = hex.EncodeToString(sum[:])
	}
	stringToSign := method + "\n" + uri + "\n" + bodyMD5 + "\n" + timestamp
	mac := hmac.New(sha256.New, []byte(secretKey))
	mac.Write([]byte(stringToSign))
	return hex.EncodeToString(mac.Sum(nil))
}

func TestClientHMACSigning(t *testing.T) {
	const (
		ak = "ak_test_123"
		sk = "sk_secret_456"
	)

	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		body, err := io.ReadAll(r.Body)
		if err != nil {
			t.Fatalf("read body: %v", err)
		}
		gotAK := r.Header.Get("X-Access-Key-Id")
		gotTS := r.Header.Get("X-Timestamp")
		gotSig := r.Header.Get("X-Signature")
		if gotAK != ak {
			t.Errorf("X-Access-Key-Id = %q, want %q", gotAK, ak)
		}
		if gotTS == "" {
			t.Errorf("X-Timestamp should not be empty")
		}
		wantSig := computeExpectedHMAC(sk, r.Method, r.URL.RequestURI(), body, gotTS)
		if gotSig != wantSig {
			t.Errorf("X-Signature = %q, want %q (uri=%s)", gotSig, wantSig, r.URL.RequestURI())
		}
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"errCode":0,"errMsg":"ok","data":{"items":[],"total":0,"page":1,"pageSize":10,"stats":{}}}`))
	}))
	defer srv.Close()

	client := NewClient(srv.URL, ak, sk)
	if _, err := client.ListSSLCertificatesWithFilter(1, 10, "example.com", "success", 30); err != nil {
		t.Fatalf("ListSSLCertificatesWithFilter failed: %v", err)
	}
}

func TestDomainNewFeatures(t *testing.T) {
	if len(SupportedDNSProviders) != 20 {
		t.Fatalf("SupportedDNSProviders len = %d, want 20", len(SupportedDNSProviders))
	}

	var gotPaths []string
	var gotImportReq ImportSSLCertificateRequest
	var gotRetryID int

	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		gotPaths = append(gotPaths, r.Method+" "+r.URL.RequestURI())
		w.Header().Set("Content-Type", "application/json")
		switch {
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/domain/ssl/certificates":
			if r.URL.Query().Get("status") != "expiring" || r.URL.Query().Get("expiringDays") != "15" {
				t.Errorf("unexpected query: %s", r.URL.RawQuery)
			}
			_, _ = w.Write([]byte(`{"errCode":0,"data":{"items":[{"id":1,"domain":"a.example.com","status":"success"}],"total":1,"page":1,"pageSize":10,"stats":{"total":1}}}`))
		case r.Method == http.MethodPost && r.URL.Path == "/api/v1/domain/ssl/certificate/import":
			if err := json.NewDecoder(r.Body).Decode(&gotImportReq); err != nil {
				t.Fatalf("decode import: %v", err)
			}
			_, _ = w.Write([]byte(`{"errCode":0,"errMsg":"ok"}`))
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/domain/ssl/certificate/providers":
			_, _ = w.Write([]byte(`{"errCode":0,"data":[{"key":"letsencrypt","name":"Let's Encrypt"},{"key":"zerossl","name":"ZeroSSL"}]}`))
		case r.Method == http.MethodPost && r.URL.Path == "/api/v1/domain/ssl/certificate/deployment-notification/retry":
			var body struct {
				ID int `json:"id"`
			}
			if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
				t.Fatalf("decode retry: %v", err)
			}
			gotRetryID = body.ID
			_, _ = w.Write([]byte(`{"errCode":0,"errMsg":"ok"}`))
		default:
			t.Errorf("unexpected request: %s %s", r.Method, r.URL.RequestURI())
			w.WriteHeader(http.StatusNotFound)
		}
	}))
	defer srv.Close()

	client := NewClient(srv.URL, "ak", "sk")

	listResp, err := client.ListSSLCertificatesWithFilter(1, 10, "", "expiring", 15)
	if err != nil {
		t.Fatalf("ListSSLCertificatesWithFilter: %v", err)
	}
	if listResp.Total != 1 || len(listResp.Items) != 1 {
		t.Fatalf("unexpected listResp: %+v", listResp)
	}

	err = client.ImportSSLCertificate(&ImportSSLCertificateRequest{
		Certificate:       "CERT_PEM",
		PrivateKey:        "KEY_PEM",
		IssuerCertificate: "CHAIN_PEM",
		Remark:            "imported",
	})
	if err != nil {
		t.Fatalf("ImportSSLCertificate: %v", err)
	}
	if gotImportReq.Certificate != "CERT_PEM" || gotImportReq.PrivateKey != "KEY_PEM" || gotImportReq.Remark != "imported" {
		t.Errorf("unexpected import req: %+v", gotImportReq)
	}

	providers, err := client.GetCertificateProviders()
	if err != nil {
		t.Fatalf("GetCertificateProviders: %v", err)
	}
	if len(providers) != 2 || providers[0].Key != "letsencrypt" {
		t.Errorf("unexpected providers: %+v", providers)
	}

	if err := client.RetryDeployNotification(42); err != nil {
		t.Fatalf("RetryDeployNotification: %v", err)
	}
	if gotRetryID != 42 {
		t.Errorf("gotRetryID = %d, want 42", gotRetryID)
	}
	if len(gotPaths) != 4 {
		t.Errorf("got %d requests, want 4", len(gotPaths))
	}
}

func TestVMDeployNewFields(t *testing.T) {
	var gotCreate CreateVMDeployTaskRequest
	var gotUpdate UpdateVMDeployTaskRequest

	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		switch {
		case r.Method == http.MethodPost && r.URL.Path == "/api/v1/deploy/vm":
			if err := json.NewDecoder(r.Body).Decode(&gotCreate); err != nil {
				t.Fatalf("decode create vm: %v", err)
			}
			_, _ = w.Write([]byte(`{"errCode":0,"errMsg":"ok"}`))
		case r.Method == http.MethodPut && r.URL.Path == "/api/v1/deploy/vm/99":
			if err := json.NewDecoder(r.Body).Decode(&gotUpdate); err != nil {
				t.Fatalf("decode update vm: %v", err)
			}
			_, _ = w.Write([]byte(`{"errCode":0,"errMsg":"ok"}`))
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/deploy/vm":
			_, _ = w.Write([]byte(`{"errCode":0,"data":{"items":[{"id":99,"taskName":"nginx-site","webServer":"nginx","configPath":"/etc/nginx/conf.d/app.conf","enableInitialHttps":true,"initialHttpPort":80,"initialHttpsPort":443,"k8sNamespace":"prod","k8sSecretName":"tls-app"}],"total":1,"page":1,"pageSize":10}}`))
		default:
			t.Errorf("unexpected request: %s %s", r.Method, r.URL.RequestURI())
			w.WriteHeader(http.StatusNotFound)
		}
	}))
	defer srv.Close()

	client := NewClient(srv.URL, "ak", "sk")

	err := client.CreateVMDeployTask(&CreateVMDeployTaskRequest{
		DomainID:              10,
		TaskName:              "iis-k8s-task",
		AgentID:               5,
		WebServer:             "iis",
		BinaryPath:            "/usr/sbin/nginx",
		ConfigPath:            "/etc/nginx/nginx.conf",
		WorkingDir:            "/etc/nginx",
		ServiceName:           "nginx.service",
		EnableInitialHTTPS:    true,
		InitialHTTPPort:       80,
		InitialHTTPSPort:      443,
		ConfirmedSharedSites:  []string{"site-a"},
		SharedSiteDomains:     []string{"a.example.com"},
		IISSiteName:           "Default Web Site",
		IISBindingInformation: "*:443:a.example.com",
		IISExpectedThumbprint: "0123456789ABCDEF0123456789ABCDEF01234567",
		K8sNamespace:          "default",
		K8sSecretName:         "app-tls",
		K8sSNI:                "a.example.com",
		K8sCredentialId:       7,
		K8sExpectedFingerprint: "SHA256:abc",
	})
	if err != nil {
		t.Fatalf("CreateVMDeployTask: %v", err)
	}
	if gotCreate.IISSiteName != "Default Web Site" || gotCreate.K8sSecretName != "app-tls" || !gotCreate.EnableInitialHTTPS {
		t.Errorf("unexpected create payload: %+v", gotCreate)
	}

	err = client.UpdateVMDeployTask(99, &UpdateVMDeployTaskRequest{
		TaskName:      "updated-nginx",
		WebServer:     "nginx",
		ServiceName:   "nginx",
		K8sNamespace:  "staging",
		K8sSecretName: "staging-tls",
	})
	if err != nil {
		t.Fatalf("UpdateVMDeployTask: %v", err)
	}
	if gotUpdate.ServiceName != "nginx" || gotUpdate.K8sNamespace != "staging" {
		t.Errorf("unexpected update payload: %+v", gotUpdate)
	}

	tasks, err := client.ListVMDeployTasks(1, 10)
	if err != nil {
		t.Fatalf("ListVMDeployTasks: %v", err)
	}
	if len(tasks.Items) != 1 || tasks.Items[0].WebServer != "nginx" || tasks.Items[0].K8sSecretName != "tls-app" {
		t.Errorf("unexpected tasks: %+v", tasks.Items)
	}
}

func TestUnifiedCloudDeploy(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		switch {
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/deploy/multi/cloud":
			_, _ = w.Write([]byte(`{"errCode":0,"data":{"items":[{"id":1,"name":"ali-prod","provider":"aliyun"}],"total":1,"page":1,"pageSize":10}}`))
		case r.Method == http.MethodPost && r.URL.Path == "/api/v1/deploy/multi/cloud":
			_, _ = w.Write([]byte(`{"errCode":0}`))
		case r.Method == http.MethodPut && r.URL.Path == "/api/v1/deploy/multi/cloud/1":
			_, _ = w.Write([]byte(`{"errCode":0}`))
		case r.Method == http.MethodDelete && r.URL.Path == "/api/v1/deploy/multi/cloud":
			_, _ = w.Write([]byte(`{"errCode":0}`))
		case r.Method == http.MethodPost && r.URL.Path == "/api/v1/deploy/multi/cloud/regions":
			_, _ = w.Write([]byte(`{"errCode":0,"data":[{"provider":"aliyun","regionId":"cn-hangzhou","localName":"华东1(杭州)"}]}`))
		case r.Method == http.MethodPost && r.URL.Path == "/api/v1/deploy/multi/cloud/resource":
			_, _ = w.Write([]byte(`{"errCode":0,"data":[{"loadBalancerId":"alb-123","listenerPort":443}]}`))
		case r.Method == http.MethodPost && r.URL.Path == "/api/v1/deploy/multi/cloud/task":
			_, _ = w.Write([]byte(`{"errCode":0,"data":{"product":"alb","taskId":"task-001","status":"pending"}}`))
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/deploy/multi/cloud/tasks":
			if r.URL.Query().Get("product") != "alb" {
				t.Errorf("expected product=alb, got %s", r.URL.RawQuery)
			}
			_, _ = w.Write([]byte(`{"errCode":0,"data":{"items":[{"id":1,"taskId":"task-001","product":"alb","provider":"aliyun","status":"success"}],"total":1,"page":1,"pageSize":10}}`))
		case r.Method == http.MethodPut && r.URL.Path == "/api/v1/deploy/multi/cloud/task/task-001":
			_, _ = w.Write([]byte(`{"errCode":0}`))
		case r.Method == http.MethodPut && r.URL.Path == "/api/v1/deploy/multi/cloud/task/status":
			_, _ = w.Write([]byte(`{"errCode":0}`))
		case r.Method == http.MethodPut && r.URL.Path == "/api/v1/deploy/multi/cloud/task/name":
			_, _ = w.Write([]byte(`{"errCode":0}`))
		case r.Method == http.MethodDelete && r.URL.Path == "/api/v1/deploy/multi/cloud/task":
			_, _ = w.Write([]byte(`{"errCode":0}`))
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/deploy/events/task-001":
			_, _ = w.Write([]byte(`{"errCode":0,"data":[{"eventId":"ev-1","taskId":"task-001","type":"INFO","stage":"bind","message":"done"}]}`))
		case r.Method == http.MethodPost && r.URL.Path == "/api/v1/deploy/retry":
			_, _ = w.Write([]byte(`{"errCode":0,"data":{"taskId":"task-001","retryCount":1,"status":"running"}}`))
		default:
			t.Errorf("unexpected request: %s %s", r.Method, r.URL.RequestURI())
			w.WriteHeader(http.StatusNotFound)
		}
	}))
	defer srv.Close()

	client := NewClient(srv.URL, "ak", "sk")

	if providers, err := client.ListMultiCloudProviders(1, 10, ""); err != nil || providers.Total != 1 {
		t.Fatalf("ListMultiCloudProviders: %v, %+v", err, providers)
	}
	if err := client.CreateMultiCloudProvider(&CreateMultiCloudProviderRequest{Name: "ali", Provider: "aliyun", AccessKey: "ak", SecretKey: "sk"}); err != nil {
		t.Fatalf("CreateMultiCloudProvider: %v", err)
	}
	if err := client.UpdateMultiCloudProvider(1, &CreateMultiCloudProviderRequest{Name: "ali2", Provider: "aliyun"}); err != nil {
		t.Fatalf("UpdateMultiCloudProvider: %v", err)
	}
	if err := client.DeleteMultiCloudProvider([]int{1}); err != nil {
		t.Fatalf("DeleteMultiCloudProvider: %v", err)
	}
	if regions, err := client.ListCloudRegions("aliyun", "alb"); err != nil || len(regions) != 1 || regions[0].RegionID != "cn-hangzhou" {
		t.Fatalf("ListCloudRegions: %v, %+v", err, regions)
	}
	if res, err := client.GetMultiCloudResource(&MultiCloudResourceRequest{Provider: "aliyun", Product: "alb", SecretID: 1, RegionID: "cn-hangzhou"}); err != nil || res == nil {
		t.Fatalf("GetMultiCloudResource: %v, %+v", err, res)
	}
	created, err := client.CreateCloudDeployTask(&CreateCloudDeployTaskRequest{
		CertID:       10,
		Product:      "alb",
		Provider:     "aliyun",
		RegionID:     "cn-hangzhou",
		TaskName:     "alb-task",
		SecretID:     1,
		ResourceID:   "alb-123",
		ListenerPort: 443,
	})
	if err != nil || created.TaskID != "task-001" {
		t.Fatalf("CreateCloudDeployTask: %v, %+v", err, created)
	}
	if list, err := client.ListCloudDeployTasks(1, 10, "", "alb", "aliyun", ""); err != nil || len(list.Items) != 1 {
		t.Fatalf("ListCloudDeployTasks: %v, %+v", err, list)
	}
	if err := client.UpdateCloudDeployTask("task-001", &CreateCloudDeployTaskRequest{TaskName: "alb-task-2"}); err != nil {
		t.Fatalf("UpdateCloudDeployTask: %v", err)
	}
	if err := client.UpdateCloudTaskStatus("task-001", "alb", false); err != nil {
		t.Fatalf("UpdateCloudTaskStatus: %v", err)
	}
	if err := client.UpdateCloudTaskName("task-001", "alb-task-3", "alb"); err != nil {
		t.Fatalf("UpdateCloudTaskName: %v", err)
	}
	if err := client.DeleteCloudTasks("task-001", "alb"); err != nil {
		t.Fatalf("DeleteCloudTasks: %v", err)
	}
	if events, err := client.GetDeployEvents("task-001"); err != nil || len(events) != 1 || events[0].EventID != "ev-1" {
		t.Fatalf("GetDeployEvents: %v, %+v", err, events)
	}
	if retryResp, err := client.RetryDeployTask("task-001", "alb"); err != nil || retryResp.RetryCount != 1 {
		t.Fatalf("RetryDeployTask: %v, %+v", err, retryResp)
	}
}

func TestAgentDiscoveryAndManifest(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		switch {
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/agent/12/sites":
			_, _ = w.Write([]byte(`{"errCode":0,"data":[{"instanceId":"nginx-1","webServer":"nginx","configPath":"/etc/nginx/nginx.conf","locatable":true,"sites":[{"siteName":"app.example.com","domains":["app.example.com"],"listenPorts":[80,443],"hasHttps":true,"parseable":true}]}]}`))
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/agent/12/iis-bindings":
			_, _ = w.Write([]byte(`{"errCode":0,"data":[{"siteName":"Default Web Site","bindingInformation":"*:443:app.example.com","thumbprint":"ABCDEF0123456789ABCDEF0123456789ABCDEF01"}]}`))
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/agent/12/k8s-secrets":
			if r.URL.Query().Get("namespace") != "prod" || r.URL.Query().Get("credentialId") != "3" {
				t.Errorf("unexpected k8s-secrets query: %s", r.URL.RawQuery)
			}
			_, _ = w.Write([]byte(`{"errCode":0,"data":{"action":"discover_k8s_secrets_result","taskId":"t-1","namespaces":["prod"],"secrets":[{"namespace":"prod","name":"app-tls","hosts":["app.example.com"],"canManage":true}]}}`))
		case r.Method == http.MethodGet && r.URL.Path == "/api/v1/agent/k8s-manifest":
			q := r.URL.Query()
			if q.Get("id") != "12" || q.Get("namespace") != "sslmanage" || q.Get("namespaces") != "prod,staging" || q.Get("clusterRole") != "false" {
				t.Errorf("unexpected k8s-manifest query: %s", r.URL.RawQuery)
			}
			_, _ = w.Write([]byte(`{"errCode":0,"data":{"manifest":"apiVersion: apps/v1\nkind: Deployment","applyCommand":"kubectl apply -f agent.yaml","namespace":"sslmanage","namespaces":["prod","staging"],"clusterRole":false}}`))
		default:
			t.Errorf("unexpected request: %s %s", r.Method, r.URL.RequestURI())
			w.WriteHeader(http.StatusNotFound)
		}
	}))
	defer srv.Close()

	client := NewClient(srv.URL, "ak", "sk")

	sites, err := client.DiscoverAgentSites(12)
	if err != nil || len(sites) != 1 || sites[0].WebServer != "nginx" || len(sites[0].Sites) != 1 {
		t.Fatalf("DiscoverAgentSites: %v, %+v", err, sites)
	}

	bindings, err := client.DiscoverAgentIISBindings(12)
	if err != nil || len(bindings) != 1 || bindings[0].SiteName != "Default Web Site" {
		t.Fatalf("DiscoverAgentIISBindings: %v, %+v", err, bindings)
	}

	k8sRes, err := client.DiscoverAgentK8sSecrets(12, "prod", 3)
	if err != nil || len(k8sRes.Secrets) != 1 || !k8sRes.Secrets[0].CanManage {
		t.Fatalf("DiscoverAgentK8sSecrets: %v, %+v", err, k8sRes)
	}

	clusterRole := false
	manifest, err := client.GetAgentK8sManifest(&GetK8sManifestRequest{
		AgentID:     12,
		Namespace:   "sslmanage",
		Namespaces:  []string{"prod", "staging"},
		ClusterRole: &clusterRole,
	})
	if err != nil || manifest.ApplyCommand == "" || manifest.ClusterRole {
		t.Fatalf("GetAgentK8sManifest: %v, %+v", err, manifest)
	}
}
