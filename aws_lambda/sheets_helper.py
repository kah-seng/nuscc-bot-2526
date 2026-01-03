import gspread
from time_helper import WEEKS
from config import SHEETS_CREDENTIALS_PATH, SPREADSHEET_ID, RAW_DATA_WORKSHEET_NAME, MEMBERS_ATTENDANCE_WORKSHEET_NAME


RAW_DATA_WORKSHEET = None
MEMBERS_WORKSHEET = None


def init_raw_data():
    global RAW_DATA_WORKSHEET

    if RAW_DATA_WORKSHEET is None:
        gc = gspread.service_account(filename=SHEETS_CREDENTIALS_PATH)
        sh = gc.open_by_key(SPREADSHEET_ID)
        RAW_DATA_WORKSHEET = sh.worksheet(RAW_DATA_WORKSHEET_NAME)
    return RAW_DATA_WORKSHEET


def init_members_attendance():
    global MEMBERS_WORKSHEET

    if MEMBERS_WORKSHEET is None:
        gc = gspread.service_account(filename=SHEETS_CREDENTIALS_PATH)
        sh = gc.open_by_key(SPREADSHEET_ID)
        MEMBERS_WORKSHEET = sh.worksheet(MEMBERS_ATTENDANCE_WORKSHEET_NAME)
    return MEMBERS_WORKSHEET


def sheets_append_attendance(name, location_name, nusnet_id, student_id, date, time, week_name):
    worksheet = init_raw_data()
    response = worksheet.append_row(
        values=(name, location_name, nusnet_id,
                student_id, date, time, week_name),
        insert_data_option='INSERT_ROWS',
        value_input_option='USER_ENTERED'
    )


def sheets_get_attendance(nusnet_id):
    worksheet = init_members_attendance()
    values = worksheet.get_all_values()

    # Remove first 2 rows
    selected_row = []
    data_rows = values[2:]
    for row in data_rows:
        if row[0] == nusnet_id:
            selected_row = row
            break

    # cell = worksheet.find(nusnet_id, in_column=1)
    # row = worksheet.row_values(cell.row)

    result = []

    j = len(selected_row) - 1
    for i in range(len(WEEKS) - 1, -1, -1):
        if WEEKS[i][1]:  # Is valid attendance week
            result.append((WEEKS[i][0], selected_row[j] == 'Y'))
            j -= 1

    # List of tuples in chronological order, where (<week name>, <boolean>)
    result.reverse()
    return result
