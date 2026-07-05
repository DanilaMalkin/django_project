from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Articles


class ArticlesAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username='danila', password='test1234')
        self.other = User.objects.create_user(username='other', password='test1234')
        self.article = Articles.objects.create(
            title='Первая статья', content='Текст', owner=self.user
        )
        self.hidden = Articles.objects.create(
            title='Черновик', content='Скрыто', owner=self.user, is_published=False
        )

    def test_list_shows_only_published(self):
        response = self.client.get('/api/v1/articles/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [a['title'] for a in response.json()]
        self.assertIn('Первая статья', titles)
        self.assertNotIn('Черновик', titles)

    def test_create_requires_auth(self):
        response = self.client.post('/api/v1/articles/', {'title': 'Новая'})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_sets_owner_automatically(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(
            '/api/v1/articles/', {'title': 'Новая', 'content': 'Текст'}
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.json()['owner']['username'], 'danila')

    def test_my_articles_returns_own_only(self):
        Articles.objects.create(title='Чужая', owner=self.other)
        self.client.force_authenticate(self.user)
        response = self.client.get('/api/v1/myarticles/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        owners = {a['owner']['username'] for a in response.json()}
        self.assertEqual(owners, {'danila'})

    def test_update_forbidden_for_non_owner(self):
        self.client.force_authenticate(self.other)
        response = self.client.patch(
            f'/api/v1/articlesfound/{self.article.pk}/', {'title': 'Взлом'}
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_update(self):
        self.client.force_authenticate(self.user)
        response = self.client.patch(
            f'/api/v1/articlesfound/{self.article.pk}/', {'title': 'Обновлено'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, 'Обновлено')

    def test_owner_can_delete(self):
        self.client.force_authenticate(self.user)
        response = self.client.delete(f'/api/v1/articlesdelete/{self.article.pk}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Articles.objects.filter(pk=self.article.pk).exists())

    def test_search_by_owner_id(self):
        response = self.client.get(f'/api/v1/articlessearch/{self.user.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.json()), 2)
