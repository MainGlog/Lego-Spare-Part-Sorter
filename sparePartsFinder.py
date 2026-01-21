import asyncio
import aiohttp
import json
import csv
import requests
from os import getenv, getcwd
from dotenv import load_dotenv
from pyodbc import connect
from time import sleep

async def fetch_from_url(url: str, timeout: float, headers = {}):
    async with aiohttp.ClientSession() as session:
        try:
            async with await session.get(url, headers=headers) as response:
                if response.status != 200:
                    print(f'Got status code {response.status} from {url}')
                    await asyncio.sleep(timeout)  # Use asyncio.sleep instead of time.sleep in async functions
                    return None
                # 2 second request limit
                await asyncio.sleep(timeout)  
                return await response.json()
        except aiohttp.ClientError as e:
            print(f'Network error while fetching {url}: {e}')
            return None

async def get_parts_from_set(set_num: str):
    url: str = 'https://rebrickable.com/api/v3/lego/sets/' + set_num + '/parts/'
    key: str = '9b5a0d1e4791dbeeedec078b8578936d'
    url += '?key=' + key

    print('Fetching data...')
    data = await fetch_from_url(url, 2.5)
    
    if data['results'][0] == None:
        print('No parts found for the set number ' + set_num + '.')
        return
    return data['results']

async def fetch_set_name(set_num: str):
    url: str = 'https://rebrickable.com/api/v3/lego/sets/' + set_num + '/'
    key: str = '9b5a0d1e4791dbeeedec078b8578936d'
    url += '?key=' + key

    data = await fetch_from_url(url, 2.5)
    return data['name']


async def create_file_for_set(set_num: str):
    set_name: str = await fetch_set_name(set_num)
    parts: json = await get_parts_from_set(set_num)
    
    file_name: str = f'set_parts/rebrickable_parts_{set_num}_{set_name}.csv'

    with open(file_name, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile, delimiter=' ')
        writer.writerow(['Part Number', 'Name', 'Color', 'Quantity', 'Is Spare Part'])
        for part in parts:
            writer.writerow([
                part['part']['part_num'], 
                part['part']['name'], 
                part['color']['name'], 
                part['quantity'],
                part['is_spare']])
    

def filter_spare_parts(data: json):
    filtered = []
    for part in data:
        if part['is_spare'] != False:
            filtered.append(part)
    return filtered

def get_set_numbers_from_file(file_name):
    set_numbers = []
    with open(file_name, newline='') as csvfile:
        reader = csv.DictReader(csvfile, delimiter = ',')
        for row in reader:
            quantity = int(row['Quantity'])
            while quantity > 0:
                set_numbers.append(row['Set Number'])
                quantity -= 1
    return set_numbers

async def main():
    sets = get_set_numbers_from_file('rebrickable_sets_mainglog.csv')
    print(sets)
    
    for set in sets:
        await create_file_for_set(sets[0])

    #parts = await get_parts_from_set('8038-1')
    #filtered = filter_spare_parts(parts)
    #print()
asyncio.run(main())