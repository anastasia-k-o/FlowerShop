from django.test import TestCase
from main.models import Bouquet, Person


class PurchaseTest(TestCase):
    def test_purchase(self):
        c = self.client
        product = Bouquet.objects.first()
        for page in ('/', '/authorisation', '/registration', '/flower', '/api/bouquet/'):
            self.assertEqual(c.get(page).status_code, 200)
        data = dict(name='Anna', email='anna@example.org', phone='12345', password='example')
        response = c.post('/api/login/', data)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('password', response.json())
        self.assertNotEqual(Person.objects.get().password, data['password'])
        c.post('/api/logout/')
        self.assertEqual(c.post('/api/signin/', dict(login=data['phone'], password='bad')).status_code, 401)
        self.assertEqual(c.post('/api/basket/', dict(bouquet_id=product.pk)).status_code, 401)
        self.assertEqual(c.post('/api/signin/', dict(login=data['email'], password=data['password'])).status_code, 200)
        for _ in range(3):
            self.assertEqual(c.post('/api/basket/', dict(bouquet_id=product.pk)).status_code, 200)
        item = c.get('/api/basket/').json()['basketdata'][0]
        c.delete('/api/basket/?item=' + str(item['id']))
        self.assertContains(c.get('/basket'), str(product.price * 2))
        self.assertEqual(c.post('/api/order/', dict(delivery=' ')).status_code, 400)
        result = c.post('/api/order/', dict(delivery='Test street', price=1, ispay=True))
        order = result.json()['orderdata'][0]
        self.assertEqual((order['count'], order['price'], order['ispay']), (2, product.price * 2, False))
        self.assertContains(c.get('/account'), 'Test street')
        self.assertEqual(c.get('/api/basket/').json()['basketdata'], [])
        self.assertEqual(c.post('/api/order/', dict(delivery='Test')).status_code, 400)
        self.assertEqual(Bouquet.objects.get(pk=product.pk).amount, product.amount - 2)
