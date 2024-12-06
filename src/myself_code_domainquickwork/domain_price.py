##curl "https://www.nazhumi.com/api/v1?registrar=xinnet&order=new" | jq
import requests
import json

url = "https://www.nazhumi.com/api/v1"


def query_domain_price(domain=".com", order="new", registrar=None, count="5"):
    payload = {"domain": domain, "order": order, "registrar": registrar, "count": count}
    try:
        respones = requests.get(url, params=payload, timeout=3)
        if respones.status_code == 200:
            fmt_json = json.dumps(respones.json(), indent=2, ensure_ascii=False)
            print(fmt_json)
        else:
            print(
                f"请求失败，状态码：{respones.status_code}, 响应内容：{respones.text}"
            )
    except requests.exceptions.RequestException as e:  # noqa: F841
        print("请求出错{e}")


# print("指定域名[后缀]，获取最便宜的注册商列表")
# query_domain_price(domain=".net", order="new", registrar="")

print("指定[注册商]，获取最便宜的域名后缀列表")
query_domain_price(registrar="juming", order="new")
