import os
import json
import urllib3
from random import randint
from config import MARK_ATTENDANCE_URL, ADMIN_TOOLS_URL


def post_telegram(method_name, payload):
    http = urllib3.PoolManager()
    telegram_access_code = os.getenv('telegram_access_code')
    telegram_api_url = 'https://api.telegram.org/bot{}/{}'.format(
        telegram_access_code, method_name)

    encoded_payload = json.dumps(payload)
    request = http.request('POST', telegram_api_url,
                           headers={'Content-Type': 'application/json'},
                           body=encoded_payload)


def send_message(chat_id, message, is_home_keyboard_buttons=True, is_admin=False, is_special_mark_attendance=False):
    print(f'Replying with: {message}')
    
    payload = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'HTML'
    }

    keyboard = []

    if is_special_mark_attendance:
        keyboard.append([
            {
                'text': 'Mark Attendance',
            },
            {
                'text': 'Check Attendance'
            }
        ])

    else:
        keyboard.append([
            {
                'text': 'Mark Attendance',
                'web_app': {
                        'url': MARK_ATTENDANCE_URL + '?random_number={0}'.format(randint(1000, 9999))
                }
            },
            {
                'text': 'Check Attendance'
            }
        ])

    keyboard.append(
        [
            {
                'text': 'Help'
            }
        ])

    if is_admin:
        # Second row
        keyboard[1].insert(0, {
            'text': 'Admin Help'
        })

        # New row
        keyboard.append([
            {
                'text': 'View Events'
            }
        ])

    if is_home_keyboard_buttons:
        payload['reply_markup'] = {
            'keyboard': keyboard,
            'one_time_keyboard': True
        }

    post_telegram('sendMessage', payload)
