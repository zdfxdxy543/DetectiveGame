import requests

# 创建城市
r = requests.post('http://localhost:8000/api/cities/', json={'name': 'TestCity_Person'})
city_id = r.json()['id']
print(f'城市ID: {city_id}')

# 创建案件
r = requests.post(f'http://localhost:8000/api/cities/{city_id}/cases/llm/')
case_id = r.json()['id']
print(f'案件ID: {case_id}')

# 获取案件详情
data = r.json()
victim_name = data['victim']['name']
suspect_name = data['suspect']['name']
print(f'\n受害者: {victim_name}')
print(f'嫌疑人: {suspect_name}')

# 检查初始状态
print(f'\n=== 初始状态 ===')
print(f'受害者揭示状态: {data["victim"].get("revealed", False)}')
print(f'嫌疑人揭示状态: {data["suspect"].get("revealed", False)}')

# 搜索嫌疑人名字
print(f'\n=== 搜索嫌疑人名字 "{suspect_name}" ===')
r = requests.post(f'http://localhost:8000/api/cases/{case_id}/search/', json={'keyword': suspect_name})
result = r.json()
print(f'搜索结果 - found: {result["found"]}')
print(f'新发现证据数: {len(result["evidences"])}')

# 检查更新后的状态
r = requests.get(f'http://localhost:8000/api/cases/{case_id}')
case_data = r.json()
case_data = case_data.get('data', case_data)
print(f'嫌疑人揭示状态: {case_data["suspect"].get("revealed", False)}')

# 搜索"血迹"（非人名）
print(f'\n=== 搜索 "血迹"（非人名）===')
r = requests.post(f'http://localhost:8000/api/cases/{case_id}/search/', json={'keyword': '血迹'})
result = r.json()
print(f'搜索结果 - found: {result["found"]}')
print(f'新发现证据数: {len(result["evidences"])}')
for ev in result['evidences']:
    print(f'  - {ev["name"]}')

print('\n=== 测试完成 ===')