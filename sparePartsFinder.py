import asyncio
import aiohttp
import json
import csv
import requests
from os import getenv, getcwd, listdir, path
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

    print(f'Fetching data for set {set_num}')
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


def create_complete_parts_list():
    set_files = listdir('set_parts')

    with open('compiled_set_parts.csv', 'w', newline='') as csvfile:
        writer = csv.writer(csvfile, delimiter=' ')
        writer.writerow(['Part Number', 'Name',	'Color', 'Quantity', 'Is Spare Part', 'Set Name', 'Set Number'])
        for file in set_files:
            formatted_file_name = file.lstrip('rebrickable_parts_').rstrip('.csv')
            name_segments = formatted_file_name.split('_')
            set_name = name_segments[1]
            set_num = name_segments[0]
            
            with open(f'set_parts/{file}', 'r') as curr_file:
                reader = csv.reader(curr_file, delimiter=' ')
                for row in reader:
                    if row[0] == 'Part Number': continue
                    writer.writerow([row[0], row[1], row[2], row[3], row[4], set_name, set_num])

def create_spare_parts_list():
    filtered = []
    with open('compiled_set_parts.csv', 'r') as csvfile:
        reader = csv.DictReader(csvfile, delimiter = ' ')
        for row in reader:
            if row['Is Spare Part'] == 'False':
                continue
            filtered.append(row)
    with open('spare_parts_list.csv', 'w', newline='') as csvfile:
        writer = csv.writer(csvfile, delimiter = ',')
        writer.writerow(['Part Number', 'Name',	'Color', 'Quantity', 'Set Name', 'Set Number'])
        for part in filtered:
            writer.writerow([part['Part Number'], part['Name'], part['Color'], part['Quantity'], part['Set Name'], part['Set Number']])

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

def group_spare_parts():

    with open('spare_parts_list.csv', 'r') as complete_spares_file:
        reader = csv.DictReader(complete_spares_file, delimiter=',')
        for row in reader:
            complete_spares.append(row)

def find_matching_spare_parts():
    complete_spares = []
    with open('spare_parts_list.csv', 'r') as complete_spares_file:
        reader = csv.DictReader(complete_spares_file, delimiter=',')
        for row in reader:
            complete_spares.append(row)

    current_spares = []
    with open('rebrickable_parts_mainglog.csv', 'r') as current_spares_file:
        reader = csv.DictReader(current_spares_file, delimiter=',')
        for row in reader:
            current_spares.append(row)

    matching_spares = []

    for part in current_spares:
        for spare in complete_spares:
            if part['Part'] != spare['Part Number'] or part['Color'] != spare['Color'] or int(part['Quantity']) < int(spare['Quantity']):
                continue
            matching_spares.append([part['Part'], spare['Name'], part['Color'], spare['Quantity'], part['Quantity']])
                            
    with open('matching_spare_parts.csv', 'w', newline='') as matching_spares_file:
        writer = csv.writer(matching_spares_file, delimiter=',')
        writer.writerow(['Part Number', 'Name', 'Color', 'Quantity', ''])
        for row in matching_spares:
            writer.writerow([row['Part'], row['Name'], row['Color'], row['Quantity'], row['Set Name'], row['Set Number']])


async def main():
    #sets = get_set_numbers_from_file('rebrickable_sets_mainglog.csv')
    #print(sets)
    
    #for set in sets:
    #    await create_file_for_set(set)
    #create_complete_parts_list()
    #create_spare_parts_list()
    find_matching_spare_parts()
asyncio.run(main())