from aiogram import Bot, types,  Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.types.input_file import FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
import asyncio
import logging
import sys

import requests

import os
from dotenv import load_dotenv

# Создаем экземпляр бота и диспетчера
load_dotenv(".env")
TOKEN = os.getenv("TOKEN")
bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

WEBHOOK_PATH = f"/{TOKEN}"
HOST = os.getenv("HOST")
# PORT = int(os.getenv("PORT"))
BASE_URL = os.getenv("BASE_URL")

from datetime import datetime

def month_year_to_datetime(month_name: str, year: int) -> datetime:
    month_translation = {
        "Январь": "January",
        "Февраль": "February",
        "Март": "March",
        "Апрель": "April",
        "Май": "May",
        "Июнь": "June",
        "Июль": "July",
        "Август": "August",
        "Сентябрь": "September",
        "Октябрь": "October",
        "Ноябрь": "November",
        "Декабрь": "December",
    }
    month_name = month_translation.get(month_name, month_name)
    date_string = f"1 {month_name} {year}"
    return datetime.strptime(date_string, "%d %B %Y")

import json

users = json.load(open("users.json", "r"))

def get_weekdays_in_month(month_name: str, year: int, target_weekdays: list) -> list:
    start_date = month_year_to_datetime(month_name, year)
    
    # Get first day of next month
    if start_date.month == 12:
        end_date = start_date.replace(year=year + 1, month=1, day=1)
    else:
        end_date = start_date.replace(month=start_date.month + 1, day=1)
    
    result = []
    current_date = start_date
    
    while current_date < end_date:
        if current_date.weekday() in target_weekdays:
            result.append(current_date)
        current_date += __import__('datetime').timedelta(days=1)
    
    return result

# Usage: get_weekdays_in_month("Январь", 2024, [0, 1, 5])  # Monday, Tuesday, Saturday