import asyncio
import base64
import pandas as pd
from io import StringIO
import configparser
from msgraph.generated.models.o_data_errors.o_data_error import ODataError
from msgraph.generated.models.file_attachment import FileAttachment
from src.automation.graph import Graph

async def main():
    # Load settings from config
    config = configparser.ConfigParser()
    config.read(['config.cfg', 'config.dev.cfg'])
    azure_settings = config['azure']

    graph: Graph = Graph(azure_settings)

    await greet_user(graph)
    user = await graph.get_user()
    # print(user.mail)  # will be None or blank
    # print(user.user_principal_name)

    choice = -1

    while choice != 0:
        print('Please choose one of the following options:')
        print('0. Exit')
        print('1. Display access token')
        print('2. List my inbox')
        print('3. Parse CSV attachments')
        print('4. Make a Graph call')

        try:
            choice = int(input())
        except ValueError:
            choice = -1

        try:
            if choice == 0:
                print('Goodbye...')
            elif choice == 1:
                await display_access_token(graph)
            elif choice == 2:
                await list_inbox(graph)
            elif choice == 3:
                await parse_csv_attachments(graph)
            elif choice == 4:
                make_graph_call(graph)
            else:
                print('Invalid choice!\n')
        except ODataError as odata_error:
            print('Error:')
            if odata_error.error:
                print(odata_error.error.code, odata_error.error.message)

async def greet_user(graph: Graph):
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

async def list_inbox(graph: Graph):
  message_page = await graph.get_inbox()
  if message_page and message_page.value:
      # Output each message's details
      for message in message_page.value:
          print('Message:', message.body_preview)
          if (
              message.from_ and
              message.from_.email_address
          ):
              print('  From:', message.from_.email_address.name or 'NONE')
          else:
              print('  From: NONE')
          print('  Status:', 'Read' if message.is_read else 'Unread')
          print('  Received:', message.received_date_time)

      # If @odata.nextLink is present (this is a link to next page of data if there is more, returned in the json file. This is to prevent APIs from returning massive payloads in one request. )
      more_available = message_page.odata_next_link is not None
      print('\nMore messages available?', more_available, '\n')

async def get_attachments(graph: Graph):
    attachment_list=[]
    message_page = await graph.get_inbox()
    if message_page and message_page.value:
        for message in message_page.value:
            if message.has_attachments: #does not account for inline attachments
                message_id = message.id

                #get attachment collection
                result = await graph.user_client.me.messages.by_message_id(message_id).attachments.get()

                if result and result.value:
                    for attachment in result.value:
                        attachment_list.append(attachment)
    return attachment_list

async def parse_csv_attachments(graph: Graph):
    attachment_list = await get_attachments(graph)
    for attachment in attachment_list:
        #only dealing with file attachments
        if isinstance(attachment, FileAttachment):
            name = attachment.name
            file_bytes = base64.b64decode(attachment.content_bytes)
            if name.endswith(".csv"):
                csv_text = file_bytes.decode("utf-8") 
                df = pd.read_csv(StringIO(csv_text))
                print(df.head())



async def make_graph_call(graph: Graph):
    # TODO
    return

# Run main
asyncio.run(main())