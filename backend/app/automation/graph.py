from configparser import SectionProxy
from msgraph import GraphServiceClient
from msgraph.generated.users.item.user_item_request_builder import UserItemRequestBuilder
from msgraph.generated.users.item.mail_folders.item.messages.messages_request_builder import MessagesRequestBuilder
from msgraph.generated.users.item.send_mail.send_mail_post_request_body import SendMailPostRequestBody
from msgraph.generated.models.message import Message
from msgraph.generated.models.item_body import ItemBody
from msgraph.generated.models.body_type import BodyType
from msgraph.generated.models.recipient import Recipient
from msgraph.generated.models.email_address import EmailAddress
from app.automation.async_device_code_credentials import AsyncDeviceCodeCredential

class Graph:
    settings: SectionProxy
    device_code_credential: AsyncDeviceCodeCredential
    user_client: GraphServiceClient
    access_token: None


    # NOTE ON AUTHENTICATION:
    # The current implementation uses AsyncDeviceCodeCredential, which requires interactive
    # sign-in. For a truly automated, non-interactive service, you should switch to
    # the Client Credentials Grant flow (app-only authentication).
    def __init__(self, config: SectionProxy):
        self.settings = config
        client_id = self.settings['CLIENT_ID']
        tenant_id = self.settings['TENANT_ID']
        # redirect_uri = self.settings['REDIRECT_URI']
        scopes = self.settings['SCOPES'].split(", ") #split scopes in config
        self.async_credentials = AsyncDeviceCodeCredential(client_id=client_id, tenant_id = tenant_id, scopes=scopes)
        self.user_client = GraphServiceClient(credentials = self.async_credentials)
        
    async def get_access_token(self):
        scopes = self.settings['SCOPES'].split(", ") #split scopes in config
        return await self.async_credentials.get_token(scopes[0])
    
    #not immediately useful. NOTE The get /me endpoint only works with authenticated users.
    #App-only authentication apps can't access this endpoint and would have to use the user's-id
    async def get_user(self):
        SHARED_MAILBOX_ADDRESS=self.settings['SHARED_MAILBOX_ADDRESS']

        # Only request specific properties using $select
        query_params = UserItemRequestBuilder.UserItemRequestBuilderGetQueryParameters(
            select=['displayName', 'mail', 'userPrincipalName']
        )
        
        request_config = UserItemRequestBuilder.UserItemRequestBuilderGetRequestConfiguration(
            query_parameters=query_params
        )
        user = await self.user_client.users[SHARED_MAILBOX_ADDRESS].get(request_configuration=request_config)
        return user
    
    async def get_inbox(self, max_messages: int = 25):
        SHARED_MAILBOX_ADDRESS = 'BMS-Energy-Data@glasgow.ac.uk'

        query_params = MessagesRequestBuilder.MessagesRequestBuilderGetQueryParameters(
            select=[
                'from',
                'isRead',
                'receivedDateTime',
                'bodyPreview',
                'hasAttachments'
            ],
            top=25,
            orderby=['receivedDateTime DESC']
        )

        request_config = MessagesRequestBuilder.MessagesRequestBuilderGetRequestConfiguration(
            query_parameters=query_params
        )

        messages = []
        response = await self.user_client.users.by_user_id(SHARED_MAILBOX_ADDRESS) \
            .mail_folders.by_mail_folder_id('inbox') \
            .messages.get(request_configuration=request_config)

        while response:
            if response.value:
                messages.extend(response.value)

            # Stop if we've collected enough
            if max_messages and len(messages) >= max_messages:
                break

            next_link = response.odata_next_link
            if not next_link:
                break

            # IMPORTANT: use with_url() for next page
            response = await self.user_client.users.by_user_id(SHARED_MAILBOX_ADDRESS) \
                .mail_folders.by_mail_folder_id('inbox') \
                .messages.with_url(next_link) \
                .get()

        return messages[:max_messages]
