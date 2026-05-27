import requests

# 创建城市
r = requests.post('http://localhost:8000/api/cities/', json={'name': 'TestCity_Person_Evidence'})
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
print(f'其他NPC: {[npc["name"] for npc in data.get("other_npcs", [])]}')

# 查看所有证据及其关联的人物
print(f'\n=== 所有证据及其关联人物 ===')
for idx, ev in enumerate(data['evidences']):
    person_info = ev.get('person_info')
    related_person_id = ev.get('related_person_id')
    related_person = person_info.get('name', '无') if person_info else '无'
    print(f'{idx+1}. [{ev["level"]}] {ev["name"]}')
    print(f'   关联人物: {related_person}')
    print(f'   关联人物ID: {related_person_id}')
    print(f'   person_info存在: {person_info is not None}')
    if person_info:
        print(f'   person_info内容: {person_info}')

print('\n=== 测试完成 ===')