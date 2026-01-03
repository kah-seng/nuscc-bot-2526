import boto3
from boto3.dynamodb.conditions import Key
from config import MEMBERS_TABLE, EVENTS_TABLE, NUSNET_IDS_TABLE, REGION


# Events table
def get_events_by_date(date, attributes=''):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(EVENTS_TABLE)

    response = table.query(
        KeyConditionExpression=Key('date').eq(date)
    )

    return response['Items']


def is_event_exists(date, location, attributes=''):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(EVENTS_TABLE)

    args = {
        'Key': {
            'date': date,
            'location': location
        }
    }
    if attributes != '':  # Return all attributes if projection expression empty
        projectionExpression = ''
        expressionAttributeNames = {}

        for i in range(len(attributes)):
            projectionExpression += '#a{0}, '.format(i)
            expressionAttributeNames['#a{0}'.format(i)] = attributes[i]

        # Remove trailing comma and space
        projectionExpression = projectionExpression[:-2]
        args['ProjectionExpression'] = projectionExpression
        args['ExpressionAttributeNames'] = expressionAttributeNames

    response = table.get_item(**args)

    return 'Item' in response


def delete_event(date, location):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(EVENTS_TABLE)

    table.delete_item(
        Key={
            'date': date,
            'location': location
        }
    )


def create_event(date, location, from_time, to_time, added_by):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(EVENTS_TABLE)

    item = {
        'date': date,
        'location': location,
        'from': from_time,
        'to': to_time,
        'added_by': added_by,
        'attendance_count': 0
    }

    table.put_item(
        Item=item
    )

    return item


def update_attendance_count(date, location, attendance_count):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(EVENTS_TABLE)

    update_expression = "SET #attrName = :attrValue"
    expression_attribute_names = {
        '#attrName': 'attendance_count'
    }
    expression_attribute_values = {
        ':attrValue': attendance_count
    }

    table.update_item(
        Key={
            'date': date,
            'location': location
        },
        ConditionExpression=Key('date').eq(
            date) & Key('location').eq(location),
        UpdateExpression=update_expression,
        ExpressionAttributeNames=expression_attribute_names,
        ExpressionAttributeValues=expression_attribute_values,
    )


# Members table
def toggle_is_special_mark_attendance(telegram_id, current_toggle):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(MEMBERS_TABLE)

    update_expression = "SET #attrName = :attrValue"
    expression_attribute_names = {
        '#attrName': 'is_special_mark_attendance'
    }
    expression_attribute_values = {
        ':attrValue': not current_toggle
    }

    table.update_item(
        Key={
            'telegram_id': telegram_id
        },
        ConditionExpression='attribute_exists(telegram_id)',
        UpdateExpression=update_expression,
        ExpressionAttributeNames=expression_attribute_names,
        ExpressionAttributeValues=expression_attribute_values,
    )


def update_last_attendance(telegram_id, last_attendance):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(MEMBERS_TABLE)

    update_expression = "SET #attrName = :attrValue"
    expression_attribute_names = {
        '#attrName': 'last_attendance'
    }
    expression_attribute_values = {
        ':attrValue': last_attendance
    }

    table.update_item(
        Key={
            'telegram_id': telegram_id
        },
        ConditionExpression='attribute_exists(telegram_id)',
        UpdateExpression=update_expression,
        ExpressionAttributeNames=expression_attribute_names,
        ExpressionAttributeValues=expression_attribute_values,
    )


def create_onboarded_user(telegram_id, name, nusnet_id, student_id):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(MEMBERS_TABLE)

    item = {
        'telegram_id': telegram_id,
        'name': name,
        'nusnet_id': nusnet_id,
        'student_id': student_id,
        'last_attendance': 'none',
        'is_onboarded': True,
        'is_admin': False
    }

    table.put_item(
        Item=item
    )

    return item


def get_user_by_telegram_id(telegram_id, attributes=''):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(MEMBERS_TABLE)

    args = {
        'Key': {
            'telegram_id': telegram_id
        }
    }
    if attributes != '':  # Return all attributes if projection expression empty
        projectionExpression = ''
        expressionAttributeNames = {}

        for i in range(len(attributes)):
            projectionExpression += '#a{0}, '.format(i)
            expressionAttributeNames['#a{0}'.format(i)] = attributes[i]

        # Remove trailing comma and space
        projectionExpression = projectionExpression[:-2]
        args['ProjectionExpression'] = projectionExpression
        args['ExpressionAttributeNames'] = expressionAttributeNames

    response = table.get_item(**args)

    if 'Item' in response:
        item = response['Item']
        return item

    else:
        return None


def create_nusnet_id_mapping(telegram_id, nusnet_id):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(NUSNET_IDS_TABLE)

    item = {
        'nusnet_id': nusnet_id,
        'telegram_id': telegram_id
    }

    table.put_item(
        Item=item
    )

    return item


# NUSNET IDs Table
def get_nusnet_id_mapping(nusnet_id, attributes=''):
    dynamodb = boto3.resource('dynamodb', region_name=REGION)
    table = dynamodb.Table(NUSNET_IDS_TABLE)

    args = {
        'Key': {
            'nusnet_id': nusnet_id
        }
    }
    if attributes != '':  # Return all attributes if projection expression empty
        projectionExpression = ''
        expressionAttributeNames = {}

        for i in range(len(attributes)):
            projectionExpression += '#a{0}, '.format(i)
            expressionAttributeNames['#a{0}'.format(i)] = attributes[i]

        # Remove trailing comma and space
        projectionExpression = projectionExpression[:-2]
        args['ProjectionExpression'] = projectionExpression
        args['ExpressionAttributeNames'] = expressionAttributeNames

    response = table.get_item(**args)

    if 'Item' in response:
        item = response['Item']
        return item

    else:
        return None


# Misc
def generate_dates(start_date: str, end_date: str):
    from datetime import datetime, timedelta
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    result = []
    current = start
    while current <= end:
        result.append(int(current.strftime("%Y%m%d")))
        current += timedelta(days=1)

    return result


# start, end = strings in YYYY-MM-DD format, days = tuple of days, 0 is Mon, 1 is Tues etc.
def generate_dates_by_days(start, end, days):
    from datetime import datetime, timedelta
    s, e = datetime.strptime(
        start, "%Y-%m-%d"), datetime.strptime(end, "%Y-%m-%d")

    return [int((s+timedelta(days=i)).strftime("%Y%m%d"))
            for i in range((e-s).days+1)
            if (s+timedelta(days=i)).weekday() in days]
