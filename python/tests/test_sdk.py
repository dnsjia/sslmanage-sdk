import hashlib
import hmac
import json
import sys
import types
import unittest
from unittest.mock import MagicMock, patch


def _ensure_requests_stub():
    if "requests" in sys.modules:
        return
    req_mod = types.ModuleType("requests")

    class _RequestException(Exception):
        pass

    class _Response:
        pass

    req_mod.Response = _Response
    req_mod.exceptions = types.SimpleNamespace(RequestException=_RequestException)
    req_mod.request = MagicMock()
    req_mod.get = MagicMock()
    sys.modules["requests"] = req_mod


_ensure_requests_stub()

from sslmanage_sdk import Client  # noqa: E402
from sslmanage_sdk.agent import AgentManager  # noqa: E402
from sslmanage_sdk.deploy import DeployManager  # noqa: E402
from sslmanage_sdk.ssl import SSLManager  # noqa: E402


class TestClientSigning(unittest.TestCase):
    def test_hmac_signature_and_headers(self):
        client = Client("https://api.example.com/", "ak_123", "sk_secret")
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"errCode": 0, "data": {"items": []}}

        with patch("sslmanage_sdk.client.requests.request", return_value=mock_resp) as mock_req, \
             patch("sslmanage_sdk.client.time.time", return_value=1700000000):
            res = client.get("/api/v1/domain/ssl/certificates", {"page": 1, "status": "success"})

        self.assertEqual(res["errCode"], 0)
        _, kwargs = mock_req.call_args
        self.assertEqual(
            kwargs["url"],
            "https://api.example.com/api/v1/domain/ssl/certificates?page=1&status=success",
        )
        headers = kwargs["headers"]
        self.assertEqual(headers["X-Access-Key-Id"], "ak_123")
        self.assertEqual(headers["X-Timestamp"], "1700000000")

        uri = "/api/v1/domain/ssl/certificates?page=1&status=success"
        string_to_sign = f"GET\n{uri}\n\n1700000000"
        expected_sig = hmac.new(
            b"sk_secret", string_to_sign.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        self.assertEqual(headers["X-Signature"], expected_sig)


class TestSSLManagerNewMethods(unittest.TestCase):
    def setUp(self):
        self.mock_client = MagicMock()
        self.mock_client.ensure_ok.side_effect = lambda r, *_: r
        self.ssl = SSLManager(self.mock_client)

    def test_import_certificate(self):
        self.mock_client.post.return_value = {"errCode": 0, "errMsg": "ok"}
        ok = self.ssl.import_certificate(
            certificate="CERT_PEM",
            private_key="KEY_PEM",
            issuer_certificate="CHAIN_PEM",
            remark="imported",
        )
        self.assertTrue(ok)
        self.mock_client.post.assert_called_once_with(
            "/api/v1/domain/ssl/certificate/import",
            {
                "certificate": "CERT_PEM",
                "privateKey": "KEY_PEM",
                "issuerCertificate": "CHAIN_PEM",
                "remark": "imported",
            },
        )

    def test_list_certificate_providers(self):
        self.mock_client.get.return_value = {
            "errCode": 0,
            "data": [{"key": "letsencrypt", "name": "Let's Encrypt"}],
        }
        providers = self.ssl.list_certificate_providers()
        self.mock_client.get.assert_called_once_with("/api/v1/domain/ssl/certificate/providers")
        self.assertEqual(len(providers), 1)
        self.assertEqual(providers[0]["key"], "letsencrypt")


class TestDeployManagerUnifiedAndVM(unittest.TestCase):
    def setUp(self):
        self.mock_client = MagicMock()
        self.deploy = DeployManager(self.mock_client)

    def test_vm_deploy_accepts_extended_kwargs(self):
        self.mock_client.post.return_value = {"errCode": 0}
        self.mock_client.put.return_value = {"errCode": 0}

        ok = self.deploy.create_vm_deploy_task(
            domain_id=10,
            task_name="k8s-task",
            private_key_path="",
            cert_path="",
            cert_chain_path="",
            command="",
            agent_id=5,
            web_server="k8s",
            k8s_namespace="prod",
            k8s_secret_name="tls-app",
            k8s_sni="app.example.com",
            k8s_credential_id=3,
            k8s_expected_fingerprint="SHA256:xyz",
            enable_initial_https=True,
            initial_http_port=80,
            initial_https_port=443,
            confirmed_shared_sites=["site-a"],
            shared_site_domains=["app.example.com"],
            iis_site_name="Default Web Site",
            iis_binding_information="*:443:app.example.com",
            iis_expected_thumbprint="AABB",
        )
        self.assertTrue(ok)
        path, payload = self.mock_client.post.call_args[0]
        self.assertEqual(path, "/api/v1/deploy/vm")
        self.assertEqual(payload["k8sNamespace"], "prod")
        self.assertEqual(payload["k8sSecretName"], "tls-app")
        self.assertEqual(payload["iisSiteName"], "Default Web Site")
        self.assertTrue(payload["enableInitialHttps"])

        ok_up = self.deploy.update_vm_deploy_task(
            99,
            task_name="k8s-task-2",
            k8s_namespace="staging",
            service_name="nginx.service",
        )
        self.assertTrue(ok_up)
        up_path, up_payload = self.mock_client.put.call_args[0]
        self.assertEqual(up_path, "/api/v1/deploy/vm/99")
        self.assertEqual(up_payload["k8sNamespace"], "staging")
        self.assertEqual(up_payload["serviceName"], "nginx.service")

    def test_unified_cloud_task_crud_retry_and_events(self):
        self.mock_client.post.return_value = {
            "errCode": 0,
            "data": {"product": "alb", "taskId": "task-1", "status": "pending"},
        }
        res = self.deploy.create_cloud_task(
            cert_id=10,
            product="alb",
            provider="aliyun",
            region_id="cn-hangzhou",
            task_name="alb-1",
            secret_id=2,
            resource_id="alb-xyz",
            listener_port=443,
        )
        self.assertEqual(res["taskId"], "task-1")
        self.assertEqual(self.mock_client.post.call_args[0][0], "/api/v1/deploy/multi/cloud/task")

        self.mock_client.get.return_value = {
            "errCode": 0,
            "data": {
                "items": [{"id": 1, "taskId": "task-1", "product": "alb", "provider": "aliyun", "resourceId": "alb-xyz", "status": "success"}],
                "total": 1,
                "page": 1,
                "pageSize": 10,
            },
        }
        listed = self.deploy.list_cloud_tasks(page=1, page_size=10, product="alb", provider="aliyun")
        self.assertEqual(self.mock_client.get.call_args[0][0], "/api/v1/deploy/multi/cloud/tasks")
        self.assertEqual(len(listed["tasks"]), 1)
        self.assertEqual(listed["tasks"][0].resource_id, "alb-xyz")

        self.mock_client.put.return_value = {"errCode": 0}
        self.assertTrue(self.deploy.update_cloud_task("task-1", taskName="alb-2"))
        self.assertEqual(self.mock_client.put.call_args[0][0], "/api/v1/deploy/multi/cloud/task/task-1")

        self.mock_client.post.return_value = {
            "errCode": 0,
            "data": {"taskId": "task-1", "retryCount": 1, "status": "running"},
        }
        retried = self.deploy.retry_task("task-1", "alb")
        self.assertEqual(self.mock_client.post.call_args[0][0], "/api/v1/deploy/retry")
        self.assertEqual(retried["retryCount"], 1)

        self.mock_client.get.return_value = {
            "errCode": 0,
            "data": [{"eventId": "ev-1", "taskId": "task-1", "message": "ok"}],
        }
        events = self.deploy.list_deploy_events("task-1")
        self.assertEqual(self.mock_client.get.call_args[0][0], "/api/v1/deploy/events/task-1")
        self.assertEqual(len(events), 1)


class TestAgentManagerDiscoveryAndManifest(unittest.TestCase):
    def setUp(self):
        self.mock_client = MagicMock()
        self.agent = AgentManager(self.mock_client)

    def test_discovery_and_manifest_routes(self):
        self.mock_client.get.return_value = {"errCode": 0, "data": [{"instanceId": "nginx-1"}]}
        sites = self.agent.discover_sites(12)
        self.mock_client.get.assert_called_with("/api/v1/agent/12/sites")
        self.assertEqual(sites[0]["instanceId"], "nginx-1")

        self.mock_client.get.return_value = {"errCode": 0, "data": [{"siteName": "Default Web Site"}]}
        bindings = self.agent.discover_iis_bindings(12)
        self.mock_client.get.assert_called_with("/api/v1/agent/12/iis-bindings")
        self.assertEqual(bindings[0]["siteName"], "Default Web Site")

        self.mock_client.get.return_value = {"errCode": 0, "data": {"secrets": [{"name": "tls-app"}]}}
        secrets = self.agent.discover_k8s_secrets(12, namespace="prod", credential_id=3)
        self.mock_client.get.assert_called_with(
            "/api/v1/agent/12/k8s-secrets", {"namespace": "prod", "credentialId": 3}
        )
        self.assertEqual(secrets["secrets"][0]["name"], "tls-app")

        self.mock_client.get.return_value = {"errCode": 0, "data": {"manifest": "kind: Deployment"}}
        manifest = self.agent.get_k8s_manifest(
            12,
            namespace="sslmanage",
            namespaces=["prod", "staging"],
            cluster_role=False,
            image="repo/agent:v1",
            server_domain="https://ssl.example.com",
        )
        self.mock_client.get.assert_called_with(
            "/api/v1/agent/k8s-manifest",
            {
                "id": 12,
                "namespace": "sslmanage",
                "namespaces": "prod,staging",
                "clusterRole": False,
                "image": "repo/agent:v1",
                "serverDomain": "https://ssl.example.com",
            },
        )
        self.assertEqual(manifest["manifest"], "kind: Deployment")


if __name__ == "__main__":
    unittest.main()
