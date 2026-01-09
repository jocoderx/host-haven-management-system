from django.test import TestCase
from django.urls import reverse
from django.conf import settings
from .models import FoodItem

class LandingPageTests(TestCase):
    def test_landing_renders(self):
        resp = self.client.get(reverse('home'))
        self.assertEqual(resp.status_code, 200)
        # ensure new portfolio title/hero is present
        self.assertContains(resp, 'Welcome to Our Guest House')
        # ensure the hero banner image or alt text is present
        self.assertContains(resp, 'Guest house banner')
        # ensure hero action buttons are removed
        self.assertNotContains(resp, 'View Rooms')
        self.assertNotContains(resp, 'View Menu')
        # map embed present and points to a maps URL
        self.assertContains(resp, '<iframe')
        self.assertContains(resp, 'maps?q=Goa')

    def test_landing_hides_navbar(self):
        resp = self.client.get(reverse('home'))
        self.assertEqual(resp.status_code, 200)
        # Ensure the global navbar is not rendered on the public landing page
        self.assertNotContains(resp, '<nav')

    def test_staff_signup_requires_access_code(self):
        settings.STAFF_SIGNUP_CODE = 'TESTCODE'
        resp = self.client.post(reverse('staff_signup'), {
            'name': 'Owner',
            'email': 'owner@example.com',
            'password': 'pass1234',
            'password2': 'pass1234',
            'access_code': 'WRONG'
        })
        self.assertContains(resp, 'Invalid access code')
        # now with correct code
        resp = self.client.post(reverse('staff_signup'), {
            'name': 'Owner',
            'email': 'owner2@example.com',
            'password': 'pass1234',
            'password2': 'pass1234',
            'access_code': 'TESTCODE'
        })
        self.assertEqual(resp.status_code, 302)