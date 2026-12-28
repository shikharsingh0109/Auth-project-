import os
import sys
from unittest.mock import patch

import build
from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse


class VercelBuildTests(TestCase):
    @patch('build.subprocess.run')
    def test_preview_build_skips_production_migrations(self, run):
        with patch.dict(os.environ, {'VERCEL_ENV': 'preview'}):
            build.main()

        run.assert_not_called()

    @patch('build.subprocess.run')
    def test_production_build_runs_migrations(self, run):
        with patch.dict(os.environ, {'VERCEL_ENV': 'production'}):
            build.main()

        run.assert_called_once_with(
            [sys.executable, 'manage.py', 'migrate', '--noinput'],
            check=True,
        )


class AuthenticationTests(TestCase):
    def test_public_pages_render(self):
        for page in ('home', 'about', 'login', 'signup', 'password_reset'):
            with self.subTest(page=page):
                self.assertEqual(self.client.get(reverse(page)).status_code, 200)

    def test_signup_creates_user_and_redirects_to_login(self):
        response = self.client.post(reverse('signup'), {
            'username': 'testuser',
            'email': 'test@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })

        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertTrue(user.check_password('StrongPass123!'))

    def test_blank_signup_shows_validation_errors(self):
        response = self.client.post(reverse('signup'), {})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)

    def test_login_authenticates_user_and_redirects_home(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='StrongPass123!',
        )

        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'StrongPass123!',
        })

        self.assertRedirects(response, reverse('home'))
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)
        self.assertContains(self.client.get(reverse('home')), 'Good to see you')

    def test_login_rejects_external_next_url(self):
        User.objects.create_user(username='testuser', password='StrongPass123!')

        response = self.client.post(
            f"{reverse('login')}?next=https://example.com/",
            {
                'username': 'testuser',
                'password': 'StrongPass123!',
                'next': 'https://example.com/',
            },
        )

        self.assertRedirects(response, reverse('home'))

    def test_logout_requires_post_and_clears_session(self):
        user = User.objects.create_user(username='testuser', password='StrongPass123!')
        self.client.force_login(user)

        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_requires_login(self):
        response = self.client.get(reverse('profile'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('profile')}")

    def test_profile_details_can_be_updated(self):
        user = User.objects.create_user(username='testuser', password='StrongPass123!')
        self.client.force_login(user)

        response = self.client.post(reverse('profile'), {
            'first_name': 'Taylor',
            'last_name': 'Rivera',
            'email': 'taylor@example.com',
        })

        self.assertRedirects(response, reverse('profile'))
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'Taylor')
        self.assertEqual(user.last_name, 'Rivera')
        self.assertEqual(user.email, 'taylor@example.com')

    def test_password_change_updates_password_and_keeps_session(self):
        user = User.objects.create_user(username='testuser', password='OldPass123!')
        self.client.force_login(user)

        response = self.client.post(reverse('password_change'), {
            'old_password': 'OldPass123!',
            'new_password1': 'StrongNewPass123!',
            'new_password2': 'StrongNewPass123!',
        })

        self.assertRedirects(response, reverse('profile'))
        user.refresh_from_db()
        self.assertTrue(user.check_password('StrongNewPass123!'))
        self.assertIn('_auth_user_id', self.client.session)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_password_reset_sends_email_without_disclosing_unknown_accounts(self):
        User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='StrongPass123!',
        )

        response = self.client.post(reverse('password_reset'), {'email': 'test@example.com'})

        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('password-reset/', mail.outbox[0].body)

        mail.outbox.clear()
        self.client.post(reverse('password_reset'), {'email': 'unknown@example.com'})
        self.assertEqual(len(mail.outbox), 0)
