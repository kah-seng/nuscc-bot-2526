from telegram_helper import send_message
from config import DISTANCE_THRESHOLD
from location_helper import get_distance_between, location_name_to_coordinates, ADDABLE_LOCATION_NAMES
from db_helper import create_onboarded_user, get_events_by_date, get_user_by_telegram_id, update_last_attendance, get_nusnet_id_mapping, create_nusnet_id_mapping, delete_event, is_event_exists, create_event, update_attendance_count, toggle_is_special_mark_attendance
from time_helper import is_valid_attendance_week, get_current_date, get_current_time, get_current_week, START_DATE_NUMBER
from sheets_helper import sheets_append_attendance, sheets_get_attendance
from messages import *


def add_event_handler(telegram_id, chat_id, text, user):
    # Remove "Delete event" from text
    text = text[9:]

    split_argument = text.strip().split(',')
    if len(split_argument) != 4:
        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + ADMIN_HELP_ADD_EVENT_MESSAGE, is_admin=True)
        return

    try:
        date = int(split_argument[0].strip())
        location = split_argument[1].strip().upper()
        from_time = int(split_argument[2].strip())
        to_time = int(split_argument[3].strip())

        is_time_valid = from_time >= 0 and to_time <= 2359 and from_time <= to_time

        if not location in ADDABLE_LOCATION_NAMES or not is_time_valid or date < get_current_date():
            # User is implicitly admin
            send_message(chat_id=chat_id,
                         message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + ADMIN_HELP_ADD_EVENT_MESSAGE, is_admin=True)
            return

        if is_event_exists(date=date, location=location):
            # User is implicitly admin
            send_message(
                chat_id=chat_id, message=ADMIN_EVENT_ALREADY_EXISTS_MESSAGE, is_admin=True)
            return

        create_event(date=date, location=location,
                     from_time=from_time, to_time=to_time, added_by=user['name'])

        # User is implicitly admin
        send_message(chat_id=chat_id, message=ADMIN_ADD_EVENT_SUCCESSFUL_MESSAGE.format(
            date, location, from_time, to_time, user['name']), is_admin=True)
        return

    except Exception as e:
        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + ADMIN_HELP_ADD_EVENT_MESSAGE, is_admin=True)
        return


def delete_event_handler(telegram_id, chat_id, text):
    # Remove "Delete event" from text
    text = text[12:]

    split_argument = text.strip().split(',')
    if len(split_argument) != 2:
        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + ADMIN_HELP_DELETE_EVENTS_MESSAGE, is_admin=True)
        return

    try:
        date = int(split_argument[0].strip())
        location = split_argument[1].strip().upper()

        if not is_event_exists(date=date, location=location):
            # User is implicitly admin
            send_message(
                chat_id=chat_id, message=ADMIN_EVENT_DOES_NOT_EXIST_MESSAGE, is_admin=True)
            return

        delete_event(date=date, location=location)

        # User is implicitly admin
        send_message(chat_id=chat_id, message=ADMIN_DELETE_EVENT_SUCCESSFUL_MESSAGE.format(
            date, location), is_admin=True)
        return

    except Exception as e:
        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + ADMIN_HELP_DELETE_EVENTS_MESSAGE, is_admin=True)
        return


def view_events_handler(telegram_id, chat_id, argument=-1):
    if argument < START_DATE_NUMBER:
        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + ADMIN_HELP_VIEW_EVENTS_MESSAGE, is_admin=True)
        return

    current_date = get_current_date()
    if argument != -1:
        current_date = argument

    events = get_events_by_date(date=current_date)
    message = '<b>Events for {0}:</b>'.format(current_date)

    count = 0
    for event in events:
        count += 1

        added_by = 'UNNAMED ADMIN'
        if 'added_by' in event:
            added_by = event['added_by']

        attendance_count = 0
        if 'attendance_count' in event:
            attendance_count = event['attendance_count']

        message += '\n\n<b>{0}. {1}</b>\n<b>Time: </b>{2:04}H to {3:04}H\n<b>Added By:</b> {4}\n<b>Attendance Count:</b> {5}'.format(
            count, event['location'], event['from'], event['to'], added_by, attendance_count)

    if count == 0:
        message += '\n\n<b>No events found</b>'

    # User is implicitly admin
    send_message(chat_id=chat_id, message=message, is_admin=True)


def manual_mark_handler(telegram_id, chat_id, text):
    # Remove "mark" from text
    text = text[4:]

    split_argument = text.strip().split(',')
    if len(split_argument) != 2:
        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: Invalid arguments, mark &lt;nusnet_id&gt;, &lt;location_name&gt;', is_admin=True)
        return

    try:
        location_name = split_argument[1].strip().upper()
        if location_name not in ADDABLE_LOCATION_NAMES:
            send_message(chat_id=chat_id,
                         message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: Invalid location name', is_admin=True)
            return
        latitude, longitude = location_name_to_coordinates(
            location_name=location_name)

        nusnet_id = split_argument[0].strip().upper()
        nusnet_id_mapping = get_nusnet_id_mapping(nusnet_id=nusnet_id)
        if nusnet_id_mapping is None:
            send_message(chat_id=chat_id,
                         message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: Invalid nusnet_id', is_admin=True)
            return

        mark_attendance_handler(
            telegram_id=int(nusnet_id_mapping['telegram_id']), chat_id=int(nusnet_id_mapping['telegram_id']), latitude=latitude, longitude=longitude)

        send_message(chat_id=chat_id,
                     message='TODO: Successful, user should receive a message', is_admin=True)
        return

    except Exception as e:
        print(e)

        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: Exception', is_admin=True)
        return


def get_user_handler(telegram_id, chat_id, text):
    # Remove "get" from text
    nusnet_id = text[3:].strip().upper()

    if len(nusnet_id) <= 0:
        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: Invalid arguments, get &lt;nusnet_id&gt;', is_admin=True)
        return

    nusnet_id_mapping = get_nusnet_id_mapping(nusnet_id=nusnet_id)

    # User is not NUSCC member
    if nusnet_id_mapping is None:
        # User is implicitly admin
        send_message(chat_id=chat_id, message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: NUSNET ID not found',
                     is_admin=True)
        return

    # NUSNET ID not mapped yet
    elif 'telegram_id' not in nusnet_id_mapping or nusnet_id_mapping['telegram_id'] == '':
        # User is implicitly admin
        send_message(chat_id=chat_id, message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: NUSNET ID not mapped yet',
                     is_admin=True)
        return

    user = get_user_by_telegram_id(
        telegram_id=nusnet_id_mapping['telegram_id'])

    # User is implicitly admin
    send_message(chat_id=chat_id,
                 message='TODO: Success, user info as follows:' + '\n\n' + str(user), is_admin=True)


def toggle_special_mark_attendance_handler(telegram_id, chat_id, text):
    # Remove "special mark" from text
    nusnet_id = text[12:].strip().upper()

    if len(nusnet_id) <= 0:
        # User is implicitly admin
        send_message(chat_id=chat_id,
                     message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: Invalid arguments, special mark &lt;nusnet_id&gt;', is_admin=True)
        return

    nusnet_id_mapping = get_nusnet_id_mapping(nusnet_id=nusnet_id)

    # User is not NUSCC member
    if nusnet_id_mapping is None:
        # User is implicitly admin
        send_message(chat_id=chat_id, message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: NUSNET ID not found',
                     is_admin=True)
        return

    # NUSNET ID not mapped yet
    elif 'telegram_id' not in nusnet_id_mapping or nusnet_id_mapping['telegram_id'] == '':
        # User is implicitly admin
        send_message(chat_id=chat_id, message=ADMIN_INVALID_ARGUMENT_MESSAGE + '\n\n' + 'TODO: NUSNET ID not mapped yet',
                     is_admin=True)
        return

    user = get_user_by_telegram_id(
        telegram_id=nusnet_id_mapping['telegram_id'])

    current_toggle = False
    if 'is_special_mark_attendance' in user:
        current_toggle = user['is_special_mark_attendance']

    toggle_is_special_mark_attendance(
        telegram_id=user['telegram_id'], current_toggle=current_toggle)

    send_message(chat_id=int(
        user['telegram_id']), message=SPECIAL_MARK_ATTENDANCE_FEATURE_ENABLED_MESSAGE if not current_toggle else SPECIAL_MARK_ATTENDANCE_FEATURE_DISABLED_MESSAGE, is_special_mark_attendance=not current_toggle)

    # User is implicitly admin
    send_message(chat_id=chat_id, message='TODO: Special attendance feature for NUSNET ID {0} is now {1}'.format(user['nusnet_id'], not current_toggle),
                 is_admin=True)


def special_mark_attendance_handler(nusnet_id, latitude, longitude):
    nusnet_id = nusnet_id.strip().upper()
    nusnet_id_mapping = get_nusnet_id_mapping(nusnet_id=nusnet_id)
    user = get_user_by_telegram_id(
        telegram_id=nusnet_id_mapping['telegram_id'])

    # User has special attendance feature enabled
    if user is not None and 'is_special_mark_attendance' in user and user['is_special_mark_attendance']:
        print(
            "Marking attendance specially for nusnet_id:\n{0}".format(nusnet_id))
        mark_attendance_handler(
            telegram_id=int(user['telegram_id']), chat_id=int(user['telegram_id']), latitude=latitude, longitude=longitude, is_special_mark_attendance=True)

    else:
        print("Special mark attendance feature not enabled for nusnet_id:\n{0}".format(
            nusnet_id))


def mark_attendance_handler(telegram_id, chat_id, latitude, longitude, is_special_mark_attendance=False):
    # if is_valid_attendance_week():
    user = get_user_by_telegram_id(telegram_id=telegram_id)
    if user['last_attendance'] == get_current_week():
        send_message(chat_id=chat_id, message=ATTENDANCE_ALREADY_MARKED_MESSAGE.format(
            user['last_attendance']), is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)
        return

    current_date = get_current_date()
    current_week_name = get_current_week()
    current_time = get_current_time()
    events = get_events_by_date(date=current_date)

    # Find closest event
    min_distance = -1
    closest_event = None
    for event in events:
        distance = get_distance_between(lat1=latitude, lon1=longitude,
                                        location=location_name_to_coordinates(location_name=event['location']))
        if min_distance == -1 or distance < min_distance:
            min_distance = distance
            closest_event = event

    # No events found
    if closest_event is None:
        print('Attendance not marked: No events found')
        send_message(
            chat_id=chat_id, message=NO_EVENTS_FOUND_MESSAGE, is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)
        return

    # User is too far from closest event
    if min_distance > DISTANCE_THRESHOLD:
        print(
            'Attendance not marked: {0}m away\nhttps://www.google.com/maps/place/{1}+{2}'.format(min_distance, latitude, longitude))
        send_message(
            chat_id=chat_id, message=INVALID_LOCATION_MESSAGE, is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)
        return

    # Valid attendance week, user close enough to event
    else:
        if current_time < closest_event['from']:
            print('Attendance not marked: Event has not started')
            send_message(chat_id=chat_id, message=EVENT_NOT_STARTED_MESSAGE.format(
                closest_event['from']), is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)
            return

        if current_time > closest_event['to']:
            print('Attendance not marked: Event is over')
            send_message(chat_id=chat_id, message=EVENT_OVER_MESSAGE.format(
                closest_event['to']), is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)
            return

        print(
            'Attendance marked: {0}, {1}\nhttps://www.google.com/maps/place/{0}+{1}'.format(latitude, longitude))

        sheets_append_attendance(
            name=user['name'],
            location_name=closest_event['location'],
            nusnet_id=user['nusnet_id'],
            student_id=user['student_id'],
            date=current_date,
            time=current_time,
            week_name=current_week_name
        )
        update_last_attendance(
            telegram_id=telegram_id, last_attendance=current_week_name)
        update_attendance_count(
            date=current_date, location=closest_event['location'], attendance_count=closest_event['attendance_count'] + 1)
        send_message(chat_id=chat_id, message=ATTENDANCE_SUCCESSFUL_MESSAGE.format(
            current_week_name, closest_event['location']), is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)
        return

    # else:
    #     send_message(chat_id=chat_id, message=INVALID_ATTENDANCE_WEEK_MESSAGE,
    #                  is_special_mark_attendance=is_special_mark_attendance)
    #     return


def check_attendance_handler(telegram_id, chat_id):
    user = get_user_by_telegram_id(telegram_id=telegram_id)

    is_special_mark_attendance = False
    if 'is_special_mark_attendance' in user and user['is_special_mark_attendance']:
        is_special_mark_attendance = user['is_special_mark_attendance']

    send_message(chat_id=chat_id, message=FETCHING_FROM_GOOGLE_SHEETS_MESSAGE,
                 is_home_keyboard_buttons=False, is_admin=user['is_admin'])

    attendance_weeks = sheets_get_attendance(nusnet_id=user['nusnet_id'])

    message = '<b><u>Attendance Record</u></b>\n'
    for week in attendance_weeks:
        message += '\n {0} {1}'.format('✅ ' if week[1] else '❌ ', week[0] +
                                       (' <b>(<u>Now</u>)</b>' if get_current_week() == week[0] else ''))

    message += '\n\n (Optional weeks are not displayed)'

    send_message(chat_id=chat_id, message=message,
                 is_admin=user['is_admin'], is_special_mark_attendance=is_special_mark_attendance)


def onboard_handler(telegram_id, chat_id, text):
    details = text.split(',')
    if len(details) != 3:
        send_message(chat_id=chat_id, message=REQUEST_DETAILS_MESSAGE,
                     is_home_keyboard_buttons=False)
        return

    name = details[0].strip().upper()
    nusnet_id = details[1].strip().upper()
    student_id = details[2].strip().upper()

    nusnet_id_mapping = get_nusnet_id_mapping(nusnet_id=nusnet_id)

    # User is not NUSCC member
    if nusnet_id_mapping is None:
        send_message(chat_id=chat_id, message=INVALID_NUSNET_ID_MESSAGE,
                     is_home_keyboard_buttons=False)
        return

    # NUSNET ID already mapped to another telegram account
    elif 'telegram_id' in nusnet_id_mapping and nusnet_id_mapping['telegram_id'] != '':
        send_message(chat_id=chat_id, message=NUSNET_ID_ALREADY_MAPPED_MESSAGE,
                     is_home_keyboard_buttons=False)
        return

    else:
        create_nusnet_id_mapping(telegram_id=telegram_id, nusnet_id=nusnet_id)

        create_onboarded_user(telegram_id=telegram_id, name=name,
                              nusnet_id=nusnet_id, student_id=student_id)

        send_message(chat_id=chat_id, message=ONBOARDING_SUCCESSFUL_MESSAGE.format(
            name, nusnet_id, student_id) + '\n\n\n' + HELP_MESSAGE)
        return
