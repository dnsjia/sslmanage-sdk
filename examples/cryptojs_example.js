/**
 * CryptoJS AES加密示例
 * 
 * 这个示例展示了与Python实现兼容的CryptoJS AES加密
 * 使用相同的密钥、IV、模式和填充方式
 */

// 需要引入CryptoJS库
// <script src="https://cdnjs.cloudflare.com/ajax/libs/crypto-js/4.1.1/crypto-js.min.js"></script>

import CryptoJS from 'crypto-js'

const key = CryptoJS.enc.Utf8.parse('1234567890123456')
const iv = CryptoJS.enc.Utf8.parse('1234567890123456')

export default {
  encrypt: (word) => {
      let srcs = CryptoJS.enc.Utf8.parse(word)
      let encrypted = CryptoJS.AES.encrypt(srcs, key, {
          iv: iv,
          mode: CryptoJS.mode.CBC,
          padding: CryptoJS.pad.Pkcs7
      })
      return encrypted.toString()
  },
  decrypt: (word) => {
      let decrypt = CryptoJS.AES.decrypt(word, key, {
          iv: iv,
          mode: CryptoJS.mode.CBC,
      })
      return CryptoJS.enc.Utf8.stringify(decrypt).toString()
  }
}

// 使用示例
/*
const crypto = CryptoService;

// 加密
const plaintext = "Hello, World!";
const encrypted = crypto.encrypt(plaintext);
console.log("加密结果:", encrypted);

// 解密
const decrypted = crypto.decrypt(encrypted);
console.log("解密结果:", decrypted);

// 验证
console.log("验证成功:", plaintext === decrypted);

// 测试中文
const chineseText = "你好，世界！";
const encryptedChinese = crypto.encrypt(chineseText);
const decryptedChinese = crypto.decrypt(encryptedChinese);
console.log("中文测试:", chineseText === decryptedChinese);
*/