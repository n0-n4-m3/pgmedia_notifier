from typing import Any, Dict, List, Optional, Union
import gspread
from gspread.utils import a1_to_rowcol
from pathlib import Path
from google.oauth2.service_account import Credentials
import pprint

from fields import month_year_to_datetime

creds_file = str(Path.cwd() / "pgmedia-notifier-7ce78a96a80d.json")
scopes = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]
creds = Credentials.from_service_account_file(creds_file, scopes=scopes)
client =gspread.authorize(creds)

def get_sheets_for_parsing( client = client, spreadsheet_id = "191Fkyq_Wd2-RZvPF-XTPt6RlqKu-WS0jcXmIBb8br6w") -> List[Dict[str, Any]]:
    spreadsheet = client.open_by_key(spreadsheet_id)
    meta = spreadsheet.fetch_sheet_metadata()  # full metadata
    sheets = []
    for s in meta.get("sheets", []):
        p = s.get("properties", {})
        if p.get("hidden", False):
            continue
        if len(p.get("title").split(" ")) == 2 and p.get("title").split(" ")[1].isdigit(): 
            sheets.append(
                {
                    "id": p.get("sheetId"),
                    "title": p.get("title"),
                }
            )
    return sheets


def get_cell_full_info(
    worksheet: str,
    cell_a1: str,
    client = client,
    spreadsheet_id: str = "191Fkyq_Wd2-RZvPF-XTPt6RlqKu-WS0jcXmIBb8br6w",
) -> Dict[str, Any]:

    spreadsheet = client.open_by_key(spreadsheet_id)
    ranges = [f"{worksheet}!{cell_a1}"]
    meta = spreadsheet.fetch_sheet_metadata(params={"ranges": ranges, "includeGridData": True})

    target_sheet = next(s for s in meta.get("sheets", []) if s.get("properties", {}).get("title") == worksheet)
    row_data = target_sheet.get("data", [])[0].get("rowData", [])
    
    return {
        "entered": row_data[0].get("values", [])[0].get("userEnteredValue")["stringValue"],
        "list_of_users": [x["userEnteredValue"] for x in row_data[0].get("values", [])[0].get("dataValidation")["condition"]["values"]]
    }

# pprint.pprint(get_sheets_for_parsing())
# pprint.pprint(get_cell_full_info("Февраль 2026", "N4"))
sheets = get_sheets_for_parsing()
if len(sheets) > 1 :
    worksheet = sorted(sheets, key=lambda x: month_year_to_datetime(x["title"].split(" ")[0], int(x["title"].split(" ")[1])), reverse=True)[0]["title"]
else:
    worksheet = sheets[0]["title"]