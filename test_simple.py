import requests

# 创建城市
print("创建城市...")
r = requests.post('http://localhost:8000/api/cities/', json={'name': 'TestCity_Simple'})
print(f"城市创建响应状态: {r.status_code}")
print(f"响应内容: {r.text}")

if r.status_code == 200:
    city_id = r.json()['id']
    print(f'城市ID: {city_id}')
    
    # 创建案件
    print("\n创建案件...")
    r = requests.post(f'http://localhost:8000/api/cities/{city_id}/cases/llm/')
    print(f"案件创建响应状态: {r.status_code}")
    print(f"响应内容: {r.text[:1000]}")