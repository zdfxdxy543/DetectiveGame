import requests

# 创建城市
r = requests.post('http://localhost:8000/api/cities/', json={'name': 'TestCity_Dep_Detail'})
city_id = r.json()['id']
print(f'城市ID: {city_id}')

# 创建案件
r = requests.post(f'http://localhost:8000/api/cities/{city_id}/cases/llm/')
case_id = r.json()['id']
print(f'案件ID: {case_id}')

# 获取案件详情
data = r.json()
print(f'\n=== 所有证据列表 ===')
for idx, ev in enumerate(data['evidences']):
    dep_info = f" | 依赖: {len(ev.get('depends_on', []))}个证据" if ev.get('depends_on') else ""
    print(f'{idx+1}. [{ev["level"]}] {ev["name"]} - 已发现: {ev["discovered"]}{dep_info}')
    if ev.get('depends_on'):
        print(f'     required_clue: {ev.get("required_clue", "无")}')
        print(f'     depends_on: {ev["depends_on"]}')

# 搜索"血迹" - 查看哪些证据符合条件但因依赖未满足而无法发现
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
evidences = case_data.get('data', {}).get('evidences', case_data.get('evidences', []))

print(f'\n=== 当前已发现证据 ===')
for idx, ev in enumerate(evidences):
    if ev['discovered']:
        print(f'{idx+1}. [{ev["level"]}] {ev["name"]}')

print('\n=== 测试完成 ===')