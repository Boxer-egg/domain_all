
import ssl
import socket
import json
import OpenSSL
import requests
from bs4 import BeautifulSoup
from aiohttp import ClientSession, TCPConnector
import asyncio

url = "https://www.bilibili.cn"
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.1 Safari/605.1.15",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

r = requests.get(url, headers=headers)
soup = BeautifulSoup(r.text, "lxml")

# 打印实际编码
# print("Response encoding:", r.encoding)

# todo: 添加"http://"


def check_dn_tdk(domain):
    """
    查询域名tdk
    """
    raw_content = r.content  # 字节码.text 存的是.content 编码后的字符串
    try:
        # 尝试不同编码
        encodings = ["utf-8", "gb18030", "gb2312", "gbk", "big5"]
        for encoding in encodings:
            try:
                decoded_content = raw_content.decode(encoding)
                soup = BeautifulSoup(decoded_content, "lxml")
                title_tag = soup.title.text if soup.title else "未发现标题"
                description_tag = soup.find("meta", attrs={"name": "description"})
                keywords_tag = soup.find("meta", attrs={"name": "keywords"})
                print(
                    f"成功使用 {encoding} 解码: \
                    标题：{title_tag}\n, \
                    描述：{description_tag}\n,\
                    关键字：{keywords_tag}\n"
                )
                break
            except UnicodeDecodeError as e:
                print(f"{encoding}失败原因：{e}")
    except Exception as e:
        print("解码意外失败:", str(e))


def check_dn_ssl(domain):
    context = ssl.create_default_context()
    with socket.create_connection((domain, 443)) as sock:
        # 建立TCP链接,得到一个TCP，socket对象。
        with context.wrap_socket(sock, server_hostname=domain) as sscok:
            # 获取证书并转换成OpenSSL对象
            # server_hostname=domain 参数用于支持 SNI（Server Name Indication），
            # 指示 SSL 握手时应向服务器发送请求的具体域名，确保与服务器提供的 SSL 证书匹配。
            cert = sscok.getpeercert(True)
            x509 = OpenSSL.crypto.load_certificate(OpenSSL.crypto.FILETYPE_ASN1, cert)

            # 获取证书详细信息
            cert_info = {
                "归属": x509.get_issuer().CN,
                "主题": x509.get_subject().CN,
                "get_notBefore": x509.get_notBefore().decode(),
                "get_notAfter": x509.get_notAfter().decode(),
                "": x509.get_serial_number(),
                # "all":x509.
            }
            return cert_info


# dn = "www.bilibili.com"

# test2 = check_dn_tdk(dn)

# print(f",\n{test2}")


async def async_check_dn_ssl(session, domain):
    try:
        async with session.get(f"https://{domain}", timeout=3) as response:
            ssl_context = response.connection.transport.get_extra_info('ssl_object')
            #cert = response._protocol.transport.get_extra_info("ssl_object").getpeercert(True)
            if not ssl_context:
                return {domain:"错误：没有可用的SSL上下文"}
            
            der_cert=ssl_context.getpeercert(binary_form=True)
            if not der_cert:
                return {domain:"错误：没有可用的证书数据"}



            x509 = OpenSSL.crypto.load_certificate(OpenSSL.crypto.FILETYPE_ASN1, der_cert)

            cert_info = {
                "归属": x509.get_issuer().CN,
                "主题": x509.get_subject().CN,
                "开始": x509.get_notBefore().decode(),
                "结束": x509.get_notAfter().decode(),
                "序列号": x509.get_serial_number(),
                "版本":x509.get_version()+1
            }
            return {domain: cert_info}
    except Exception as e:
        return {domain: f"Error:{e}"}


async def run_async_check_dn_ssl():
    ssl_context = ssl.create_default_context()
    #ssl_context.check_hostname = False
    #ssl_context.verify_mode = ssl.CERT_NONE
    dn_list = ["ftchinese.com", "baidu.com", "beian.miit.gov.cn", "qq.com"] 

    conn = TCPConnector(ssl=ssl_context)
    async with ClientSession(connector=conn) as session:
        tasks = [async_check_dn_ssl(session, domain) for domain in dn_list]
        results = await asyncio.gather(*tasks)
        # 用`asyncio.gather`来等待这些任务完成
        for result in results:
            if isinstance(result,dict):
                print(json.dumps(result,indent=2,ensure_ascii=False))
            else:
                print(f"有错误{str(result)}")

            


if __name__ == "__main__":
    asyncio.run(run_async_check_dn_ssl())