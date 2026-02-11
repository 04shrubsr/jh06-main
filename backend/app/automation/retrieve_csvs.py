import asyncio
import base64
import os
import hashlib
import pandas as pd
from io import StringIO
import configparser
from msgraph.generated.models.o_data_errors.o_data_error import ODataError
from msgraph.generated.models.file_attachment import FileAttachment
from app.automation.graph import Graph

# function to generate a unique filename for each csv
def safe_filename(message_id: str, attachment_id: str, original_name: str) -> str:
    # Combine message_id + attachment_id
    combined = f"{message_id}_{attachment_id}"
    
    # Create a short hash (8-12 chars is usually enough)
    hash_id = hashlib.sha1(combined.encode('utf-8')).hexdigest()[:12]
    
    # Sanitize original name (remove dangerous characters)
    sanitized_name = original_name.replace("/", "_").replace("\\", "_")
    
    return f"{hash_id}_{sanitized_name}"

async def retrieve_csvs():
    config = configparser.ConfigParser()
    
    # In Docker, config.cfg is mounted at /code/config.cfg
    # Try the simple path first
    config_path = "/code/config.cfg"
    
    # Fallback to relative path for local development
    if not os.path.exists(config_path):
        config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "config.cfg"))
    
    print(f"Looking for config at: {config_path}")
    config.read([config_path])
    
    if not config.has_section('azure'):
        raise ValueError(f"Config file at {config_path} is missing [azure] section")
    
    azure_settings = config['azure']
    
    graph: Graph = Graph(azure_settings)
    
    try:
        await save_csvs_to_file(graph)
    except ODataError as odata_error:
        print('Error:')
        if odata_error.error:
            print(odata_error.error.code, odata_error.error.message)
            
async def status_report(graph: Graph):
  user = await graph.get_user()
  if user:
      print('Hello,', user.display_name)
      # For Work/school accounts, email is in mail property
      # Personal accounts, email is in userPrincipalName
      #THIS IS IMPORTANT AND WILL NEED TO BE CHANGED
      print('Email:', user.mail or user.user_principal_name, '\n')

async def display_access_token(graph: Graph):
    token = await graph.get_access_token()
    print(f'Access token: {token} \n')
    return

async def get_attachments(graph: Graph):
    SHARED_MAILBOX_ADDRESS=graph.settings['SHARED_MAILBOX_ADDRESS']
    attachment_list=[]
    messages = await graph.get_inbox()
    if messages:
        for message in messages:
            if message.has_attachments: #does not account for inline attachments
                message_id = message.id
                
                #get attachment collection
                result = await graph.user_client \
                    .users.by_user_id(SHARED_MAILBOX_ADDRESS) \
                    .messages.by_message_id(message.id) \
                    .attachments.get()

                if result and result.value:
                    for attachment in result.value:
                        attachment_list.append((message.id, attachment))
    return attachment_list


#main method to parse the csv file attachments
async def save_csvs_to_file(graph: Graph):
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    FILES_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "..", "files"))
    
    print(f"FILES_DIR is: {FILES_DIR}")  # Debug output
    
    attachment_list = await get_attachments(graph)
    print(f"Found {len(attachment_list)} attachments")  # Debug output
    
    for message_id, attachment in attachment_list:
        if isinstance(attachment, FileAttachment):
            name = attachment.name
            print(f"Processing attachment: {name}")  # Debug output
            
            file_bytes = base64.b64decode(attachment.content_bytes)
            if name.endswith(".csv"):
                csv_text = file_bytes.decode("utf-8") 
                df = pd.read_csv(StringIO(csv_text))
                columns = list(df.columns)
                save_path = None
                file_type = None

                # Total file detection
                total_columns = ['ConsumerName', 'MPR', 'MPRAlias', 'Site', 
                             'AMRSchedule', 'ReadDate', 'Reading', 'ConsumptionProfileDate',
                             'ProfileDateConsumption', 'H0030', 'H0100', 'H0130', 'H0200', 
                             'H0230', 'H0300', 'H0330', 'H0400', 'H0430', 'H0500', 'H0530',
                             'H0600', 'H0630', 'H0700', 'H0730', 'H0800', 'H0830', 'H0900', 
                             'H0930', 'H01000', 'H01030', 'H01100', 'H01130', 'H01200', 'H01230', 
                             'H01300', 'H01330', 'H01400', 'H01430', 'H01500', 'H01530', 'H01600', 
                             'H01630', 'H01700', 'H01730', 'H01800', 'H01830', 'H01900', 'H01930', 
                             'H02000', 'H02030', 'H02100', 'H02130', 'H02200', 'H02230', 'H02300', 
                             'H02330', 'H02400', 'ReportingUnit']
                
                # Check if it's a Total file
                if columns == total_columns:
                    unique_name = safe_filename(message_id, attachment.id, name)
                    save_path = os.path.join(FILES_DIR, "Total", unique_name)
                    file_type = "Total"
                
                # Check if it's a BMS file
                elif columns and columns[0].lower() == "timestamp":
                    #poor way of not saving DHW csvs.
                    if name!="GilmorehillCampus_DHW_Energy_Report_.csv":
                        unique_name = safe_filename(message_id, attachment.id, name)
                        save_path = os.path.join(FILES_DIR, "BMS", unique_name)
                        file_type = "BMS"
                
                # Save the file if we identified its type
                if save_path:
                    os.makedirs(os.path.dirname(save_path), exist_ok=True)
                    if os.path.exists(save_path):
                        print(f"Skipping existing file: {os.path.basename(save_path)}")
                        continue

                    with open(save_path, "w", encoding="utf-8") as f:
                        f.write(csv_text)
                    print(f"Saved {file_type} file: {name} to {save_path}")
                else:
                    print(f"Unknown file type, skipping: {name}")
                    print(f"  Columns: {columns[:3]}...")  # Show first 3 columns
    
    print("Finished processing all attachments")

# Run program
asyncio.run(retrieve_csvs())