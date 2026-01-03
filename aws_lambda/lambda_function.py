import os
import json
from telegram_helper import send_message
from db_helper import get_user_by_telegram_id
from messages import *
from handlers import *
from time_helper import get_current_week
from config import DEV_TELEGRAM_IDS


def lambda_handler(event, context):
    try:
        # Get body
        body = json.loads(event['body'])
        print(body)

        if 'special_mark_attendance_data' in body:
            data = body['special_mark_attendance_data']
            special_mark_attendance_handler(
                nusnet_id=data['nusnet_id'], latitude=data['latitude'], longitude=data['longitude'])
            return {
                'statusCode': 200
            }

        # Verify secret token
        x_telegram_bot_api_secret_token = os.getenv(
            'x_telegram_bot_api_secret_token')
        if 'headers' not in event or 'x-telegram-bot-api-secret-token' not in event['headers'] or event['headers']['x-telegram-bot-api-secret-token'] != x_telegram_bot_api_secret_token:
            print(
                'Invalid x-telegram-bot-api-secret-token\n{0}'.format(event['headers']))
            return {
                'statusCode': 200
            }

        message = body['message']
        telegram_id = message['from']['id']
        chat_id = message['chat']['id']

        # From web app
        if 'web_app_data' in message:
            data = json.loads(message['web_app_data']['data'])

            # Mark attendance
            if data['action'] == 'mark_attendance':
                if not data['is_successful']:
                    send_message(chat_id=chat_id,
                                 message=MARK_ATTENDANCE_UNSUCCESSFUL_MESSAGE)
                    return {
                        'statusCode': 200
                    }

                mark_attendance_handler(telegram_id=telegram_id, chat_id=chat_id,
                                        latitude=data['latitude'], longitude=data['longitude'])

                return {
                    'statusCode': 200
                }

        # From telegram chat
        elif 'text' in message:
            text = message['text'].lower().strip()

            # Ping
            if text == 'ping':
                print('Pinged\nHeaders: {0}\nBody: {1}'.format(
                    event['headers'], body))
                send_message(chat_id=chat_id, message=PING_MESSAGE.format(
                    telegram_id, context.aws_request_id, context.log_stream_name), is_home_keyboard_buttons=False)
                return {
                    'statusCode': 200
                }

            # Handle onboarding if: user does not exist, or exist but not onboarded yet
            user = get_user_by_telegram_id(telegram_id=telegram_id)

            if user == None or not user['is_onboarded']:
                onboard_handler(telegram_id=telegram_id,
                                chat_id=chat_id, text=text)
                return {
                    'statusCode': 200
                }

            is_special_mark_attendance = False
            if 'is_special_mark_attendance' in user and user['is_special_mark_attendance']:
                is_special_mark_attendance = user['is_special_mark_attendance']

            # Start of command checking
            if text == '/help' or text == 'help':
                send_message(chat_id=chat_id,
                             message=HELP_MESSAGE, is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)
                return {
                    'statusCode': 200
                }

            elif text == 'check attendance':
                # if telegram_id not in DEV_TELEGRAM_IDS:
                #     send_message(chat_id=chat_id,
                #                  message='Command under maintenance, please try again later', is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)

                #     return {
                #         'statusCode': 200
                #     }

                check_attendance_handler(
                    telegram_id=telegram_id, chat_id=chat_id)
                return {
                    'statusCode': 200
                }

            elif text == '/mark_attendance' or text == 'mark attendance':
                if is_special_mark_attendance:
                    send_message(chat_id=chat_id,
                                 message=SPECIAL_MARK_ATTENDANCE_URL.format(user['nusnet_id']), is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)

                else:
                    send_message(chat_id=chat_id,
                                 message=INVALID_MARK_ATTENDANCE_COMMAND_MESSAGE, is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)

                return {
                    'statusCode': 200
                }

            elif user['is_admin']:
                split_text = text.split(" ")

                if len(split_text) >= 2 and split_text[0] == 'dev' and split_text[1] == 'help' and telegram_id in DEV_TELEGRAM_IDS:
                    send_message(
                        chat_id=chat_id, message='debug\nmark\nget\nspecial mark', is_admin=user['is_admin'])

                elif split_text[0] == 'debug' and telegram_id in DEV_TELEGRAM_IDS:
                    # from db_helper import batch_write_events, batch_delete_events
                    # batch_write_events()
                    # batch_delete_events()
                    # from sheets_helper import sheets_append_attendance
                    # sheets_append_attendance(
                    #     'name', 'location_name', 'nusnet_id', 'student_id', 'date', 'time', 'week_name')
                    # check_attendance_handler(
                    #     telegram_id=telegram_id, chat_id=chat_id)
                    # from db_helper import batch_send_messages
                    # batch_send_messages()
                    send_message(chat_id=chat_id, message=EXCEPTION_MESSAGE.format(
                        context.aws_request_id, context.log_stream_name), is_admin=user['is_admin'])

                elif split_text[0] == 'mark' and telegram_id in DEV_TELEGRAM_IDS:
                    manual_mark_handler(
                        telegram_id=telegram_id, chat_id=chat_id, text=text)

                elif split_text[0] == 'get' and telegram_id in DEV_TELEGRAM_IDS:
                    get_user_handler(
                        telegram_id=telegram_id, chat_id=chat_id, text=text)

                elif len(split_text) >= 2 and split_text[0] == 'special' and split_text[1] == 'mark' and telegram_id in DEV_TELEGRAM_IDS:
                    toggle_special_mark_attendance_handler(
                        telegram_id=telegram_id, chat_id=chat_id, text=text)

                elif len(split_text) >= 2 and split_text[0] == 'admin' and split_text[1] == 'help':
                    send_message(
                        chat_id=chat_id, message=ADMIN_HELP_MESSAGE, is_admin=user['is_admin'])

                elif len(split_text) >= 2 and split_text[0] == 'view' and split_text[1] == 'events':
                    try:
                        argument = get_current_date()
                        if len(split_text) >= 3:
                            argument = int(split_text[2])
                        view_events_handler(
                            telegram_id=telegram_id, chat_id=chat_id, argument=argument)

                    except Exception as e:
                        send_message(
                            chat_id=chat_id, message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + ADMIN_HELP_VIEW_EVENTS_MESSAGE, is_admin=user['is_admin'])

                elif len(split_text) >= 2 and split_text[0] == 'add' and split_text[1] == 'event':
                    add_event_handler(
                        telegram_id=telegram_id, chat_id=chat_id, text=text, user=user)

                elif len(split_text) >= 2 and split_text[0] == 'delete' and split_text[1] == 'event':
                    delete_event_handler(
                        telegram_id=telegram_id, chat_id=chat_id, text=text)

                else:
                    send_message(
                        chat_id=chat_id, message=INVALID_COMMAND_MESSAGE, is_admin=user['is_admin'])

                return {
                    'statusCode': 200
                }

            else:
                send_message(
                    chat_id=chat_id, message=INVALID_COMMAND_MESSAGE, is_admin=user['is_admin'])
                return {
                    'statusCode': 200
                }

        # Invalid action like sending images or location
        else:
            send_message(
                chat_id=chat_id, message=INVALID_COMMAND_MESSAGE)
            return {
                'statusCode': 200
            }

    except Exception as e:
        print('Exception occured:\n{0}'.format(e))
        print('Body:\n{}'.format(body))
        if 'message' in body:
            message = body['message']
            if 'chat' in message:
                chat_id = message['chat']['id']
                send_message(chat_id=chat_id, message=EXCEPTION_MESSAGE.format(
                    context.aws_request_id, context.log_stream_name), is_home_keyboard_buttons=False)

    return {
        'statusCode': 200
    }
