import requests

# 创建城市
r = requests.post('http://localhost:8000/api/cities/', json={'name': 'TestCity4'})
city_id = r.json()['id']
print(f'City ID: {city_id}')

# 创建案件
r = requests.post(f'http://localhost:8000/api/cities/{city_id}/cases/llm/')
case_id = r.json()['id']
print(f'Case ID: {case_id}')

# 检查初始状态
data = r.json()
suspect_name = data['suspect']['name']
print(f'\n=== 初始状态 ===')
print(f'受害者: {data["victim"]["name"]}')
print(f'嫌疑人: {suspect_name}')
print(f'嫌疑人完整数据: {data["suspect"]}')

# 搜索嫌疑人名字来揭示他
print(f'\n=== 搜索 "{suspect_name}" ===')
r = requests.post(f'http://localhost:8000/api/cases/{case_id}/search/', json={'keyword': suspect_name})
print(f'响应状态码: {r.status_code}')
result = r.json()
updated = result['updated_case']
print(f'搜索结果 - found: {result["found"]}')
print(f'搜索结果 - 新证据数: {len(result["evidences"])}')
print(f'嫌疑人: {updated["suspect"]["name"]}')
print(f'嫌疑人完整数据: {updated["suspect"]}')
if 'debug' in result:
    print(f'调试信息:')
    for line in result['debug']:
        print(f'  - {line}')

# 再次搜索另一个关键词
print(f'\n=== 再次搜索 "指纹" ===')
r = requests.post(f'http://localhost:8000/api/cases/{case_id}/search/', json={'keyword': '指纹'})
print(f'响应状态码: {r.status_code}')
result = r.json()
updated2 = result['updated_case']
print(f'搜索结果 - found: {result["found"]}')
print(f'搜索结果 - 新证据数: {len(result["evidences"])}')
print(f'嫌疑人: {updated2["suspect"]["name"]}')
print(f'嫌疑人完整数据: {updated2["suspect"]}')

print('\n=== 测试完成 ===')