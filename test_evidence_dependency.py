import requests

# 创建城市
r = requests.post('http://localhost:8000/api/cities/', json={'name': 'TestCity_Dep'})
city_id = r.json()['id']
print(f'城市ID: {city_id}')

# 创建案件
r = requests.post(f'http://localhost:8000/api/cities/{city_id}/cases/llm/')
case_id = r.json()['id']
print(f'案件ID: {case_id}')

# 获取初始证据
data = r.json()
print(f'\n=== 初始证据（已发现）===')
for idx, ev in enumerate(data['evidences']):
    if ev['discovered']:
        print(f'{idx+1}. {ev["name"]} - {ev["description"]}')

# 搜索"血迹" - 应该只显示已发现载体相关的血迹证据
print(f'\n=== 搜索 "血迹" ===')
r = requests.post(f'http://localhost:8000/api/cases/{case_id}/search/', json={'keyword': '血迹'})
result = r.json()
print(f'搜索结果 - found: {result["found"]}')
print(f'新发现证据数: {len(result["evidences"])}')
for ev in result['evidences']:
    print(f'  - {ev["name"]}')

# 获取更新后的案件状态
r = requests.get(f'http://localhost:8000/api/cases/{case_id}')
case_data = r.json()
print(f'\n=== 当前已发现证据 ===')
evidences = case_data.get('data', {}).get('evidences', case_data.get('evidences', []))
for idx, ev in enumerate(evidences):
    if ev['discovered']:
        print(f'{idx+1}. {ev["name"]} (level={ev["level"]})')

print('\n=== 测试完成 ===')