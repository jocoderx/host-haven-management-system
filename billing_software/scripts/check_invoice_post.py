from django.test import Client
from core.models import Customer, Room
import re, time
c=Client()
# create unique customer and room
cust=Customer.objects.create(name='SubmitTest', email=f'submit{int(time.time()*1000)}@example.com')
room=Room.objects.create(room_number=str(int(time.time()*1000)%1000), price=600.00)
print('cust', cust.id, 'room', room.id)
data={ 'customer':str(cust.id),'room_no':room.room_number,'total_members':'1','items-TOTAL_FORMS':'1','items-INITIAL_FORMS':'0','items-MIN_NUM_FORMS':'0','items-MAX_NUM_FORMS':'1000','items-0-room':str(room.id),'items-0-description':'Room charge','items-0-quantity':'1','items-0-unit_price':'600','guest-TOTAL_FORMS':'0','guest-INITIAL_FORMS':'0','guest-MIN_NUM_FORMS':'0','guest-MAX_NUM_FORMS':'1000'}
resp=c.post('/invoices/add/', data, HTTP_HOST='127.0.0.1')
print('status', resp.status_code)
text=resp.content.decode()
errs=re.findall(r'<ul class="errorlist">(.*?)</ul>', text, re.S)
print('errorlists count', len(errs))
for e in errs:
    s=re.sub('<[^>]+>','',e).strip()
    print('ERRORBLOCK:\n', s)
# Also save the content to a file for manual inspection
open('tmp_invoice_post_response.html','w', encoding='utf-8').write(text)
print('\nWrote tmp_invoice_post_response.html')