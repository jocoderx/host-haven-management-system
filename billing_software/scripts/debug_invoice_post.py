from django.test import Client
from core.models import Customer, Room
import time, re
c=Client()
cust=Customer.objects.create(name='SubmitTest', email=f'submit{int(time.time()*1000)}@example.com')
room=Room.objects.create(room_number=str(int(time.time()*1000)%1000), price=600.00)
data={'customer':str(cust.id),'room_no':room.room_number,'total_members':'1','items-TOTAL_FORMS':'1','items-INITIAL_FORMS':'0','items-MIN_NUM_FORMS':'0','items-MAX_NUM_FORMS':'1000','items-0-description':'Room charge','items-0-quantity':'1','items-0-unit_price':'600'}
resp=c.post('/invoices/add/', data)
text=resp.content.decode()
print('status', resp.status_code)
open('tmp_invoice_post_response.html','w', encoding='utf-8').write(text)
print('wrote tmp_invoice_post_response.html')
# show any error blocks
errs=re.findall(r'<ul class="errorlist">(.*?)</ul>', text, re.S)
print('error blocks:', len(errs))
for e in errs:
    s=re.sub('<[^>]+>','',e).strip()
    print('ERRORBLOCK:\n', s)
