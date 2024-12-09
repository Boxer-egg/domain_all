import socket
import ssl
import json
import OpenSSL


def check_dn_ssl(domain):
    context = ssl.create_default_context()
    try:
        with socket.create_connection((domain, 443)) as sock:
            print(f"Connected to {domain}:443")
            try:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    print(f"SSL connection established to {domain}")
                    # 获取证书并转换成OpenSSL对象
                    cert = ssock.getpeercert(True)
                    if not cert:
                        print(f"No certificate received from {domain}")
                        return None
                    x509 = OpenSSL.crypto.load_certificate(
                        OpenSSL.crypto.FILETYPE_ASN1, cert
                    )

                    # 获取证书详细信息
                    cert_info = {
                        "归属": x509.get_issuer().CN,
                        "主题": x509.get_subject().CN,
                        "开始": x509.get_notBefore().decode(),
                        "结束": x509.get_notAfter().decode(),
                        "版本": x509.get_version() + 1,
                    }
                    return cert_info
            except ssl.SSLError as e:
                print(f"SSL error while connecting to {domain}: {e}")
                return None
            except OpenSSL.crypto.Error as e:
                print(f"OpenSSL error while processing certificate from {domain}: {e}")
                return None
    except socket.error as e:
        print(f"Socket error while connecting to {domain}: {e}")
        return None


# 测试函数
result = check_dn_ssl("beian.miit.gov.cn")
if result:
    print("Certificate information :")
    print(json.dumps(result, indent=4, ensure_ascii=False))
else:
    print("Failed to retrieve certificate information.")
