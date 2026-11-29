# Create your tests here.

from django.test import TestCase, RequestFactory, override_settings
from django.urls import reverse, resolve
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image
from . import views
import io
import tempfile
from .models import (
    Forum, Comment, Grade, Event,
    Announcement, Survey, SurveyPage, SurveyAnswer,
    SurveySubmission, SurveyResponse, Poll, PollOption, Vote,
    GalleryItem, Material, MaterialAttachment,
    Portfolio, PortfolioItem, PortfolioAttachment
)
from .views import (
    ForumListView, ForumCreateView,
    GradeCreateView, SurveyUpdateView,
    SurveySubmissionCreateView, SurveyResultsView,
    PollCreateView, PollUpdateView, PollDeleteView,
    PollOptionCreateView, VoteCreateView, PollResultsView,
    GalleryItemCreateView, GalleryItemUpdateView, GalleryItemDeleteView,
    MaterialUpdateView, MaterialAttachmentCreateView, MaterialAttachmentDeleteView,
    PortfolioCreateView, PortfolioUpdateView,
    PortfolioItemCreateView, PortfolioAttachmentCreateView, PortfolioAttachmentDeleteView
)
from .forms import (
    ForumForm, CommentForm, GradeForm, AnnouncementForm,
    EventForm, SurveyForm, SurveyPageForm, SurveyAnswerForm,
    SurveySubmissionForm, PollForm, PollOptionForm, VoteForm,
    GalleryItemForm, MaterialForm, MaterialAttachmentForm,
    PortfolioForm, PortfolioItemForm, PortfolioAttachmentForm
)

# Models

@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ModelsComprehensiveTestCase(TestCase):

    def setUp(self):
        self.user_teacher = User.objects.create_user(username='teacher_1', password='testpassword')
        self.user_student = User.objects.create_user(username='student_1', password='testpassword')

    def test_forum_and_comment_creation(self):
        forum_topic = Forum.objects.create(
            title="Програмування на Python",
            forum="Обговорюємо основи Django.",
            creator=self.user_teacher
        )
        self.assertEqual(forum_topic.title, "Програмування на Python")
        self.assertEqual(str(forum_topic), "Програмування на Python")
        self.assertIsNotNone(forum_topic.post_date)
        comment_text = "Дякую за тему, дуже корисно!"
        comment = Comment.objects.create(
            comment=comment_text,
            creator=self.user_student,
            forum=forum_topic
        )
        self.assertEqual(comment.comment, comment_text)
        self.assertEqual(str(comment), comment_text)   
        self.assertEqual(forum_topic.comments.count(), 1)
        self.assertEqual(forum_topic.comments.first(), comment)

    def test_grade_creation(self):
        grade_record = Grade.objects.create(
            grade=11,
            subject="Математика",
            student=self.user_student,
            teacher=self.user_teacher
        )
        self.assertEqual(grade_record.grade, 11)
        self.assertEqual(grade_record.subject, "Математика")
        
        expected_str = f'{self.user_student} - Математика, 11'
        self.assertEqual(str(grade_record), expected_str)

    def test_event_creation(self):
        start = timezone.now()
        end = start + timezone.timedelta(hours=2)
        
        event = Event.objects.create(
            title="Екзамен з Алгебри",
            description="Приготуйте калькулятори",
            start_date=start,
            end_date=end,
            creator=self.user_teacher
        )
        self.assertEqual(event.title, "Екзамен з Алгебри")
        self.assertEqual(str(event), "Екзамен з Алгебри")
        self.assertTrue(event.end_date > event.start_date)

    def test_announcement_creation(self):
        announcement = Announcement.objects.create(
            title="Канікули!",
            content="З наступного понеділка починаються осінні канікули.",
            creator=self.user_teacher
        )
        self.assertEqual(announcement.title, "Канікули!")
        self.assertEqual(str(announcement), "Канікули!")

    def test_survey_full_structure(self):
        survey = Survey.objects.create(
            title="Опитування про якість навчання",
            creator=self.user_teacher
        )
        self.assertEqual(survey.title, "Опитування про якість навчання")
        self.assertEqual(str(survey), "Опитування про якість навчання")

        question_text = "Чи подобається вам формат лекцій?"
        page = SurveyPage.objects.create(
            question=question_text,
            survey=survey
        )
        self.assertEqual(page.question, question_text)
        self.assertEqual(str(page), question_text)
        self.assertEqual(survey.pages.count(), 1)

        answer_text = "Так, дуже зручно"
        answer = SurveyAnswer.objects.create(
            answer=answer_text,
            page=page
        )
        self.assertEqual(answer.answer, answer_text)
        self.assertEqual(str(answer), answer_text)
        self.assertEqual(page.answers.count(), 1)

    def test_survey_submission_and_response(self):
        survey = Survey.objects.create(title="Опитування для проходження", creator=self.user_teacher)
        page = SurveyPage.objects.create(question="Ваше враження?", survey=survey)
        answer1 = SurveyAnswer.objects.create(answer="Чудово", page=page)
        answer2 = SurveyAnswer.objects.create(answer="Добре", page=page)

        submission = SurveySubmission.objects.create(survey=survey, user=self.user_student)
        self.assertEqual(survey.submissions.count(), 1)
        self.assertEqual(self.user_student.survey_submissions.count(), 1)

        response = SurveyResponse.objects.create(
            submission=submission,
            page=page,
            answer=answer1
        )
        self.assertEqual(submission.responses.count(), 1)
        self.assertEqual(response.answer, answer1)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SurveyResponse.objects.create(
                    submission=submission,
                    page=page,
                    answer=answer2
                )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                SurveySubmission.objects.create(survey=survey, user=self.user_student)

    def test_poll_option_and_vote(self):
        poll = Poll.objects.create(title="Яку мову вчимо далі?", creator=self.user_teacher)
        self.assertEqual(str(poll), "Яку мову вчимо далі?")

        opt1 = PollOption.objects.create(option="Python", poll=poll)
        opt2 = PollOption.objects.create(option="JavaScript", poll=poll)
        self.assertEqual(str(opt1), "Python")
        self.assertEqual(poll.options.count(), 2)

        vote = Vote.objects.create(user=self.user_student, poll=poll, option=opt1)
        self.assertEqual(poll.votes.count(), 1)
        self.assertEqual(opt1.votes.count(), 1)
        self.assertEqual(vote.option, opt1)

        with self.assertRaises(IntegrityError):
            Vote.objects.create(user=self.user_student, poll=poll, option=opt2)

    def test_gallery_item_creation(self):
        fake_image = SimpleUploadedFile(
            name='test_photo.jpg',
            content=b'fake_image_bytes',
            content_type='image/jpeg'
        )
        item = GalleryItem.objects.create(
            title="Випускний 2026",
            image=fake_image,
            uploader=self.user_teacher
        )
        self.assertEqual(item.title, "Випускний 2026")
        self.assertEqual(str(item), "Випускний 2026")
        self.assertEqual(self.user_teacher.gallery_images.count(), 1)

    def test_material_and_attachments(self):
        material = Material.objects.create(
            title="Лекція 1: Вступ до Django",
            description="Конспект та корисні посилання",
            creator=self.user_teacher
        )
        self.assertEqual(str(material), "Лекція 1: Вступ до Django")
        self.assertEqual(self.user_teacher.materials.count(), 1)

        attachment_link = MaterialAttachment.objects.create(
            attachment_type=MaterialAttachment.AttachmentChoices.YOUTUBE,
            link="https://youtube.com",
            material=material
        )
        self.assertEqual(str(attachment_link), "Лекція 1: Вступ до Django - youtube")
        self.assertEqual(material.attachments.count(), 1)

    def test_portfolio_full_structure(self):
        portfolio = Portfolio.objects.create(
            title="Портфоліо студента",
            description="Мої навчальні проєкти",
            creator=self.user_student
        )
        self.assertEqual(str(portfolio), "Портфоліо студента")
        self.assertEqual(self.user_student.portfolio, portfolio)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Portfolio.objects.create(title="Друге портфоліо", creator=self.user_student)

        item = PortfolioItem.objects.create(
            title="Веб-додаток на Django",
            description="Командний проєкт",
            portfolio=portfolio
        )
        self.assertEqual(str(item), "Веб-додаток на Django")
        self.assertEqual(portfolio.items.count(), 1)

        fake_file = SimpleUploadedFile("report.pdf", b"pdf_content", content_type="application/pdf")
        attachment = PortfolioAttachment.objects.create(
            attachment_type=PortfolioAttachment.AttachmentChoices.FILE,
            file=fake_file,
            portfolio_item=item
        )
        self.assertEqual(str(attachment), "Веб-додаток на Django - file")
        self.assertEqual(item.attachments.count(), 1)

# Views

@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class EducationalViewsRequestFactoryTestCase(TestCase):

    def setUp(self):
        self.factory = RequestFactory()
        
        self.student = User.objects.create_user(username='student_user', password='password123')
        self.teacher = User.objects.create_user(username='teacher_user', password='password123', is_staff=True)
        
        self.forum = Forum.objects.create(
            title="Стара тема",
            forum="Текст теми",
            creator=self.teacher
        )
        self.survey = Survey.objects.create(
            title="Старе опитування",
            creator=self.teacher
        )


    def test_forum_list_view_accessible_by_anyone(self):
        request = self.factory.get('/core/forums/')
        view = ForumListView.as_view()
        response = view(request)
        self.assertEqual(response.status_code, 200)

    def test_forum_create_view_denied_for_student(self):
        request = self.factory.get('/core/forums/create/')
        request.user = self.student
        
        view = ForumCreateView.as_view()
        
        with self.assertRaises(PermissionDenied):
            view(request)

    def test_forum_create_view_allowed_for_staff_and_saves_data(self):
        form_data = {
            'title': 'Новий форум від фабрики',
            'forum': 'Опис нового форуму'
        }
        request = self.factory.post('/core/forums/create/', data=form_data)
        request.user = self.teacher
        
        view = ForumCreateView.as_view(success_url='/core/forums/')
        response = view(request)
        
        self.assertEqual(response.status_code, 302)
        
        self.assertTrue(Forum.objects.filter(title='Новий форум від фабрики').exists())
        created_forum = Forum.objects.get(title='Новий форум від фабрики')
        self.assertEqual(created_forum.creator, self.teacher)


    def test_grade_create_view_saves_teacher_automatically(self):
        form_data = {
            'grade': 12,
            'subject': 'Інформатика',
            'student': self.student.id
        }
        request = self.factory.post('/core/grades/create/', data=form_data)
        request.user = self.teacher
        
        view = GradeCreateView.as_view(success_url='/core/grades/')
        response = view(request)
        
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Grade.objects.filter(subject='Інформатика', grade=12).exists())
        
        grade_record = Grade.objects.get(subject='Інформатика')
        self.assertEqual(grade_record.teacher, self.teacher)



    def test_survey_update_denied_for_non_creator(self):
        request = self.factory.get(f'/core/surveys/{self.survey.pk}/update/')
        request.user = self.student
        
        view = SurveyUpdateView.as_view()
        
        with self.assertRaises(PermissionDenied):
            view(request, pk=self.survey.pk)

    def test_survey_update_allowed_for_creator(self):
        request = self.factory.get(f'/core/surveys/{self.survey.pk}/update/')
        request.user = self.teacher
        
        view = SurveyUpdateView.as_view()
        response = view(request, pk=self.survey.pk)
        
        self.assertEqual(response.status_code, 200)

    def test_survey_submission_create_and_duplicate_denied(self):
        page = SurveyPage.objects.create(question="Питання 1", survey=self.survey)
        answer = SurveyAnswer.objects.create(answer="Відповідь 1", page=page)

        form_data = {f'page_{page.pk}': answer.pk}
        request = self.factory.post(f'/core/surveys/{self.survey.pk}/submit/', data=form_data)
        request.user = self.student

        view = SurveySubmissionCreateView.as_view(success_url='/core/surveys/')
        response = view(request, survey_pk=self.survey.pk)

        self.assertEqual(response.status_code, 302)
        self.assertTrue(SurveySubmission.objects.filter(survey=self.survey, user=self.student).exists())
        self.assertEqual(SurveyResponse.objects.count(), 1)

        request_repeat = self.factory.post(f'/core/surveys/{self.survey.pk}/submit/', data=form_data)
        request_repeat.user = self.student
        with self.assertRaises(PermissionDenied):
            view(request_repeat, survey_pk=self.survey.pk)

    def test_survey_results_view_permissions_and_calculation(self):
        page = SurveyPage.objects.create(question="Оцініть курс", survey=self.survey)
        ans_yes = SurveyAnswer.objects.create(answer="Так", page=page)
        ans_no = SurveyAnswer.objects.create(answer="Ні", page=page)

        sub = SurveySubmission.objects.create(survey=self.survey, user=self.student)
        SurveyResponse.objects.create(submission=sub, page=page, answer=ans_yes)

        req_student = self.factory.get(f'/core/surveys/{self.survey.pk}/results/')
        req_student.user = self.student
        view = SurveyResultsView.as_view(template_name='dummy.html')
        with self.assertRaises(PermissionDenied):
            view(req_student, pk=self.survey.pk)

        req_teacher = self.factory.get(f'/core/surveys/{self.survey.pk}/results/')
        req_teacher.user = self.teacher
        response = view(req_teacher, pk=self.survey.pk)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context_data['total_submissions'], 1)
        page_result = response.context_data['results'][0]
        self.assertEqual(page_result['total_responses'], 1)
        self.assertEqual(page_result['answers'][0]['percentage'], 100.0)
        self.assertEqual(page_result['answers'][1]['percentage'], 0)


    def test_poll_and_option_creation(self):
        req_poll = self.factory.post('/core/polls/create/', data={'title': 'Нове голосування'})
        req_poll.user = self.teacher
        view_poll = PollCreateView.as_view(success_url='/core/polls/')
        resp_poll = view_poll(req_poll)

        self.assertEqual(resp_poll.status_code, 302)
        poll = Poll.objects.get(title='Нове голосування')
        self.assertEqual(poll.creator, self.teacher)

        req_opt_denied = self.factory.post(f'/core/polls/{poll.pk}/options/create/', data={'option': 'Варіант А'})
        req_opt_denied.user = self.student
        view_opt = PollOptionCreateView.as_view(success_url='/core/polls/')
        with self.assertRaises(PermissionDenied):
            view_opt(req_opt_denied, poll_pk=poll.pk)

        req_opt_ok = self.factory.post(f'/core/polls/{poll.pk}/options/create/', data={'option': 'Варіант А'})
        req_opt_ok.user = self.teacher
        resp_opt = view_opt(req_opt_ok, poll_pk=poll.pk)
        self.assertEqual(resp_opt.status_code, 302)
        self.assertEqual(poll.options.count(), 1)

    def test_vote_create_and_poll_results(self):
        poll = Poll.objects.create(title="Вибір дати", creator=self.teacher)
        opt1 = PollOption.objects.create(option="Понеділок", poll=poll)

        req_early = self.factory.post(f'/core/polls/{poll.pk}/vote/', data={'option': opt1.pk})
        req_early.user = self.student
        view_vote = VoteCreateView.as_view(success_url='/core/polls/')
        with self.assertRaises(PermissionDenied):
            view_vote(req_early, poll_pk=poll.pk)

        opt2 = PollOption.objects.create(option="Середа", poll=poll)
        req_vote = self.factory.post(f'/core/polls/{poll.pk}/vote/', data={'option': opt1.pk})
        req_vote.user = self.student
        resp_vote = view_vote(req_vote, poll_pk=poll.pk)
        self.assertEqual(resp_vote.status_code, 302)
        self.assertEqual(Vote.objects.filter(user=self.student, poll=poll).count(), 1)

        req_revote = self.factory.post(f'/core/polls/{poll.pk}/vote/', data={'option': opt2.pk})
        req_revote.user = self.student
        view_vote(req_revote, poll_pk=poll.pk)
        self.assertEqual(Vote.objects.filter(user=self.student, poll=poll).count(), 1)
        self.assertEqual(Vote.objects.get(user=self.student, poll=poll).option, opt2)

        req_res = self.factory.get(f'/core/polls/{poll.pk}/results/')
        req_res.user = self.teacher
        view_res = PollResultsView.as_view(template_name='dummy.html')
        resp_res = view_res(req_res, pk=poll.pk)
        self.assertEqual(resp_res.status_code, 200)
        self.assertEqual(resp_res.context_data['total_votes'], 1)


    def test_gallery_item_create_and_permissions(self):
        file_obj = io.BytesIO()
        image = Image.new('RGB', (10, 10), color='red')
        image.save(file_obj, 'PNG')
        file_obj.seek(0)

        fake_img = SimpleUploadedFile('photo.png', file_obj.read(), content_type='image/png')
        req = self.factory.post('/core/gallery/create/', data={'title': 'Фото з уроку', 'image': fake_img})
        req.user = self.student

        view = GalleryItemCreateView.as_view(success_url='/core/gallery/', template_name='dummy.html')
        response = view(req)
        self.assertEqual(response.status_code, 302)

        item = GalleryItem.objects.get(title='Фото з уроку')
        self.assertEqual(item.uploader, self.student)

        req_del = self.factory.post(f'/core/gallery/{item.pk}/delete/')
        req_del.user = self.teacher
        del_view = GalleryItemDeleteView.as_view(success_url='/core/gallery/')
        with self.assertRaises(PermissionDenied):
            del_view(req_del, pk=item.pk)


    def test_material_update_and_attachment_create(self):
        material = Material.objects.create(title="Конспект", description="Опис", creator=self.teacher)

        req_upd_denied = self.factory.post(
            f'/core/materials/{material.pk}/update/',
            data={'title': 'Зламаний заголовок', 'description': 'Опис'}
        )
        req_upd_denied.user = self.student
        upd_view = MaterialUpdateView.as_view(success_url='/core/materials/')
        with self.assertRaises(PermissionDenied):
            upd_view(req_upd_denied, pk=material.pk)

        att_data = {
            'attachment_type': 'link',
            'link': 'https://djangoproject.com'
        }
        req_att = self.factory.post(f'/core/materials/{material.pk}/attachments/create/', data=att_data)
        req_att.user = self.teacher
        att_view = MaterialAttachmentCreateView.as_view(success_url='/core/materials/')
        resp_att = att_view(req_att, material_pk=material.pk)

        self.assertEqual(resp_att.status_code, 302)
        self.assertEqual(material.attachments.count(), 1)

    def test_portfolio_and_items_flow(self):
        req_port = self.factory.post(
            '/core/portfolio/create/',
            data={'title': 'Моє портфоліо', 'description': 'Проєкти'}
        )
        req_port.user = self.student
        view_port = PortfolioCreateView.as_view(success_url='/core/portfolio/')
        resp_port = view_port(req_port)

        self.assertEqual(resp_port.status_code, 302)
        portfolio = Portfolio.objects.get(creator=self.student)

        req_item = self.factory.post(
            f'/core/portfolio/{portfolio.pk}/items/create/',
            data={'title': 'Бот на Python', 'description': 'Telegram бот'}
        )
        req_item.user = self.student
        view_item = PortfolioItemCreateView.as_view(success_url='/core/portfolio/')
        resp_item = view_item(req_item, portfolio_pk=portfolio.pk)
        self.assertEqual(resp_item.status_code, 302)

        item = PortfolioItem.objects.get(title='Бот на Python')

        req_att = self.factory.post(
            f'/core/portfolio/items/{item.pk}/attachments/create/',
            data={'attachment_type': 'link', 'link': 'https://github.com'}
        )
        req_att.user = self.student
        view_att = PortfolioAttachmentCreateView.as_view(success_url='/core/portfolio/')
        resp_att = view_att(req_att, portfolio_item_pk=item.pk)
        self.assertEqual(resp_att.status_code, 302)
        self.assertEqual(item.attachments.count(), 1)

        attachment = item.attachments.first()
        req_del = self.factory.post(f'/core/portfolio/attachments/{attachment.pk}/delete/')
        req_del.user = self.teacher
        del_view = PortfolioAttachmentDeleteView.as_view(success_url='/core/portfolio/')

# Forms

class EducationalPlatformFormsTestCase(TestCase):

    def setUp(self):
        self.student = User.objects.create_user(username='student_for_forms', password='password123')
        self.teacher = User.objects.create_user(username='teacher_for_forms', password='password123')
        self.survey = Survey.objects.create(title="Тестове опитування", creator=self.teacher)
        self.page = SurveyPage.objects.create(question="Якесь питання?", survey=self.survey)

    def test_forum_form(self):
        form_data = {'title': 'Тема', 'forum': 'Зміст теми'}
        form = ForumForm(data=form_data)
        self.assertTrue(form.is_valid())

        form_invalid = ForumForm(data={'title': '', 'forum': 'Текст'})
        self.assertFalse(form_invalid.is_valid())
        self.assertIn('title', form_invalid.errors)

    def test_comment_form(self):
        form_data = {'comment': 'Мій коментар'}
        form = CommentForm(data=form_data)
        self.assertTrue(form.is_valid())

        form_invalid = CommentForm(data={'comment': ''})
        self.assertFalse(form_invalid.is_valid())

    def test_grade_form(self):
        form_data = {
            'grade': 12,
            'subject': 'Математика',
            'student': self.student.id
        }
        form = GradeForm(data=form_data)
        self.assertTrue(form.is_valid())

        form_invalid = GradeForm(data={'grade': 'дванадцять', 'subject': 'Математика', 'student': self.student.id})
        self.assertFalse(form_invalid.is_valid())
        self.assertIn('grade', form_invalid.errors)

    def test_announcement_form(self):
        form_data = {'title': 'Важливо', 'content': 'Текст оголошення'}
        form = AnnouncementForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_event_form(self):
        now = timezone.now()
        form_data = {
            'title': 'Зустріч',
            'description': 'Опис події',
            'start_date': now,
            'end_date': now + timezone.timedelta(hours=1)
        }
        form = EventForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_survey_form(self):
        form_data = {'title': 'Опитування про їдальню'}
        form = SurveyForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_survey_page_form(self):
        form_data = {
            'question': 'Вам подобається меню?',
            'order': 1
        }
        form = SurveyPageForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_survey_answer_form(self):
        form_data = {'answer': 'Так, дуже'}
        form = SurveyAnswerForm(data=form_data)
        self.assertTrue(form.is_valid())

    def _create_test_image(self, name='test.png'):
        import io
        from PIL import Image

        file_obj = io.BytesIO()
        image = Image.new('RGB', (10, 10), color='blue')
        image.save(file_obj, 'PNG')
        file_obj.seek(0)
        return SimpleUploadedFile(name, file_obj.read(), content_type='image/png')

    def test_event_form_invalid_dates(self):
        now = timezone.now()
        form = EventForm(data={
            'title': 'Некоректна подія',
            'description': 'Опис',
            'start_date': now,
            'end_date': now - timezone.timedelta(hours=1)
        })
        self.assertFalse(form.is_valid())
        self.assertIn('End date cannot be before start date', form.non_field_errors())

    def test_survey_submission_form(self):
        empty_survey = Survey.objects.create(title="Порожнє опитування", creator=self.teacher)
        form_empty = SurveySubmissionForm(data={}, survey=empty_survey)
        self.assertFalse(form_empty.is_valid())
        self.assertIn('No questions in this survey.', form_empty.non_field_errors())

        answer = SurveyAnswer.objects.create(answer="Так", page=self.page)
        form_valid = SurveySubmissionForm(
            data={f'page_{self.page.pk}': answer.pk},
            survey=self.survey
        )
        self.assertTrue(form_valid.is_valid())

    def test_poll_and_poll_option_forms(self):
        poll_form = PollForm(data={'title': 'Опитування дня'})
        self.assertTrue(poll_form.is_valid())

        poll_form_invalid = PollForm(data={'title': ''})
        self.assertFalse(poll_form_invalid.is_valid())

        opt_form = PollOptionForm(data={'option': 'Перший варіант'})
        self.assertTrue(opt_form.is_valid())

    def test_vote_form_queryset_filtering(self):
        poll1 = Poll.objects.create(title="Опитування 1", creator=self.teacher)
        poll2 = Poll.objects.create(title="Опитування 2", creator=self.teacher)

        opt_from_poll1 = PollOption.objects.create(option="Варіант 1", poll=poll1)
        opt_from_poll2 = PollOption.objects.create(option="Варіант 2", poll=poll2)

        form_valid = VoteForm(data={'option': opt_from_poll1.pk}, poll=poll1)
        self.assertTrue(form_valid.is_valid())

        form_wrong_poll = VoteForm(data={'option': opt_from_poll2.pk}, poll=poll1)
        self.assertFalse(form_wrong_poll.is_valid())
        self.assertIn('option', form_wrong_poll.errors)

    def test_gallery_item_form(self):
        img = self._create_test_image('gallery.png')
        form = GalleryItemForm(data={'title': 'Фото'}, files={'image': img})
        self.assertTrue(form.is_valid())

        form_no_img = GalleryItemForm(data={'title': 'Без фото'})
        self.assertFalse(form_no_img.is_valid())
        self.assertIn('image', form_no_img.errors)

    def test_material_and_attachment_forms(self):
        mat_form = MaterialForm(data={'title': 'Тема уроку', 'description': 'Конспект'})
        self.assertTrue(mat_form.is_valid())

        att_no_file = MaterialAttachmentForm(data={'attachment_type': 'file'})
        self.assertFalse(att_no_file.is_valid())
        self.assertIn('file', att_no_file.errors)

        att_no_img = MaterialAttachmentForm(data={'attachment_type': 'image'})
        self.assertFalse(att_no_img.is_valid())
        self.assertIn('image', att_no_img.errors)

        att_no_link = MaterialAttachmentForm(data={'attachment_type': 'youtube'})
        self.assertFalse(att_no_link.is_valid())
        self.assertIn('link', att_no_link.errors)

        fake_file = SimpleUploadedFile('notes.txt', b'hello world', content_type='text/plain')
        att_valid_file = MaterialAttachmentForm(
            data={'attachment_type': 'file'},
            files={'file': fake_file}
        )
        self.assertTrue(att_valid_file.is_valid())

        att_valid_link = MaterialAttachmentForm(
            data={'attachment_type': 'link', 'link': 'https://example.com'}
        )
        self.assertTrue(att_valid_link.is_valid())

    def test_portfolio_item_and_attachment_forms(self):
        port_form = PortfolioForm(data={'title': 'Моє портфоліо', 'description': 'Опис'})
        self.assertTrue(port_form.is_valid())

        item_form = PortfolioItemForm(data={'title': 'Проєкт 1', 'description': 'Деталі'})
        self.assertTrue(item_form.is_valid())

        att_invalid = PortfolioAttachmentForm(data={'attachment_type': 'image'})
        self.assertFalse(att_invalid.is_valid())
        self.assertIn('image', att_invalid.errors)

        img = self._create_test_image('portfolio.png')
        att_valid_img = PortfolioAttachmentForm(
            data={'attachment_type': 'image'},
            files={'image': img}
        )
        self.assertTrue(att_valid_img.is_valid())

# Urls

class UrlsComprehensiveTestCase(TestCase):

    def test_forum_and_comment_urls(self):
        self.assertEqual(resolve(reverse('forum_list')).func.view_class, views.ForumListView)
        self.assertEqual(resolve(reverse('forum_detail', kwargs={'pk': 1})).func.view_class, views.ForumDetailView)
        self.assertEqual(resolve(reverse('forum_create')).func.view_class, views.ForumCreateView)
        self.assertEqual(resolve(reverse('forum_update', kwargs={'pk': 1})).func.view_class, views.ForumUpdateView)
        self.assertEqual(resolve(reverse('forum_delete', kwargs={'pk': 1})).func.view_class, views.ForumDeleteView)
        self.assertEqual(resolve(reverse('comment_list', kwargs={'forum_pk': 1})).func.view_class, views.CommentListView)
        self.assertEqual(resolve(reverse('comment_create', kwargs={'forum_pk': 1})).func.view_class, views.CommentCreateView)

    def test_grade_urls(self):
        self.assertEqual(resolve(reverse('grade_list')).func.view_class, views.GradeListView)
        self.assertEqual(resolve(reverse('grade_create')).func.view_class, views.GradeCreateView)
        self.assertEqual(resolve(reverse('grade_update', kwargs={'pk': 1})).func.view_class, views.GradeUpdateView)
        self.assertEqual(resolve(reverse('grade_delete', kwargs={'pk': 1})).func.view_class, views.GradeDeleteView)

    def test_event_urls(self):
        self.assertEqual(resolve(reverse('event_list')).func.view_class, views.EventListView)
        self.assertEqual(resolve(reverse('event_detail', kwargs={'pk': 1})).func.view_class, views.EventDetailView)
        self.assertEqual(resolve(reverse('event_create')).func.view_class, views.EventCreateView)
        self.assertEqual(resolve(reverse('event_update', kwargs={'pk': 1})).func.view_class, views.EventUpdateView)
        self.assertEqual(resolve(reverse('event_delete', kwargs={'pk': 1})).func.view_class, views.EventDeleteView)

    def test_announcement_urls(self):
        self.assertEqual(resolve(reverse('announcement_list')).func.view_class, views.AnnouncementListView)
        self.assertEqual(resolve(reverse('announcement_create')).func.view_class, views.AnnouncementCreateView)
        self.assertEqual(resolve(reverse('announcement_update', kwargs={'pk': 1})).func.view_class, views.AnnouncementUpdateView)
        self.assertEqual(resolve(reverse('announcement_delete', kwargs={'pk': 1})).func.view_class, views.AnnouncementDeleteView)

    def test_survey_urls(self):
        self.assertEqual(resolve(reverse('survey_list')).func.view_class, views.SurveyListView)
        self.assertEqual(resolve(reverse('survey_create')).func.view_class, views.SurveyCreateView)
        self.assertEqual(resolve(reverse('survey_detail', kwargs={'pk': 1})).func.view_class, views.SurveyDetailView)
        self.assertEqual(resolve(reverse('survey_update', kwargs={'pk': 1})).func.view_class, views.SurveyUpdateView)
        self.assertEqual(resolve(reverse('survey_delete', kwargs={'pk': 1})).func.view_class, views.SurveyDeleteView)
        self.assertEqual(resolve(reverse('survey_submit', kwargs={'survey_pk': 1})).func.view_class, views.SurveySubmissionCreateView)
        self.assertEqual(resolve(reverse('survey_results', kwargs={'pk': 1})).func.view_class, views.SurveyResultsView)

        self.assertEqual(resolve(reverse('survey_page_create', kwargs={'survey_pk': 1})).func.view_class, views.SurveyPageCreateView)
        self.assertEqual(resolve(reverse('survey_page_update', kwargs={'pk': 1})).func.view_class, views.SurveyPageUpdateView)
        self.assertEqual(resolve(reverse('survey_page_delete', kwargs={'pk': 1})).func.view_class, views.SurveyPageDeleteView)

        self.assertEqual(resolve(reverse('survey_answer_create', kwargs={'page_pk': 1})).func.view_class, views.SurveyAnswerCreateView)
        self.assertEqual(resolve(reverse('survey_answer_update', kwargs={'pk': 1})).func.view_class, views.SurveyAnswerUpdateView)
        self.assertEqual(resolve(reverse('survey_answer_delete', kwargs={'pk': 1})).func.view_class, views.SurveyAnswerDeleteView)

    def test_poll_and_vote_urls(self):
        self.assertEqual(resolve(reverse('poll_list')).func.view_class, views.PollListView)
        self.assertEqual(resolve(reverse('poll_create')).func.view_class, views.PollCreateView)
        self.assertEqual(resolve(reverse('poll_detail', kwargs={'pk': 1})).func.view_class, views.PollDetailView)
        self.assertEqual(resolve(reverse('poll_update', kwargs={'pk': 1})).func.view_class, views.PollUpdateView)
        self.assertEqual(resolve(reverse('poll_delete', kwargs={'pk': 1})).func.view_class, views.PollDeleteView)
        self.assertEqual(resolve(reverse('poll_vote', kwargs={'poll_pk': 1})).func.view_class, views.VoteCreateView)
        self.assertEqual(resolve(reverse('poll_results', kwargs={'pk': 1})).func.view_class, views.PollResultsView)

        self.assertEqual(resolve(reverse('poll_option_list', kwargs={'poll_pk': 1})).func.view_class, views.PollOptionListView)
        self.assertEqual(resolve(reverse('poll_option_create', kwargs={'poll_pk': 1})).func.view_class, views.PollOptionCreateView)
        self.assertEqual(resolve(reverse('poll_option_update', kwargs={'pk': 1})).func.view_class, views.PollOptionUpdateView)
        self.assertEqual(resolve(reverse('poll_option_delete', kwargs={'pk': 1})).func.view_class, views.PollOptionDeleteView)

    def test_gallery_urls(self):
        self.assertEqual(resolve(reverse('gallery_list', kwargs={'user_pk': 1})).func.view_class, views.GalleryItemListView)
        self.assertEqual(resolve(reverse('gallery_create')).func.view_class, views.GalleryItemCreateView)
        self.assertEqual(resolve(reverse('gallery_detail', kwargs={'pk': 1})).func.view_class, views.GalleryItemDetailView)
        self.assertEqual(resolve(reverse('gallery_update', kwargs={'pk': 1})).func.view_class, views.GalleryItemUpdateView)
        self.assertEqual(resolve(reverse('gallery_delete', kwargs={'pk': 1})).func.view_class, views.GalleryItemDeleteView)

    def test_material_urls(self):
        self.assertEqual(resolve(reverse('material_list', kwargs={'user_pk': 1})).func.view_class, views.MaterialListView)
        self.assertEqual(resolve(reverse('material_create')).func.view_class, views.MaterialCreateView)
        self.assertEqual(resolve(reverse('material_detail', kwargs={'pk': 1})).func.view_class, views.MaterialDetailView)
        self.assertEqual(resolve(reverse('material_update', kwargs={'pk': 1})).func.view_class, views.MaterialUpdateView)
        self.assertEqual(resolve(reverse('material_delete', kwargs={'pk': 1})).func.view_class, views.MaterialDeleteView)

        self.assertEqual(resolve(reverse('material_attachment_list', kwargs={'material_pk': 1})).func.view_class, views.MaterialAttachmentListView)
        self.assertEqual(resolve(reverse('material_attachment_create', kwargs={'material_pk': 1})).func.view_class, views.MaterialAttachmentCreateView)
        self.assertEqual(resolve(reverse('material_attachment_detail', kwargs={'pk': 1})).func.view_class, views.MaterialAttachmentDetailView)
        self.assertEqual(resolve(reverse('material_attachment_update', kwargs={'pk': 1})).func.view_class, views.MaterialAttachmentUpdateView)
        self.assertEqual(resolve(reverse('material_attachment_delete', kwargs={'pk': 1})).func.view_class, views.MaterialAttachmentDeleteView)

    def test_portfolio_urls(self):
        self.assertEqual(resolve(reverse('portfolio_create')).func.view_class, views.PortfolioCreateView)
        self.assertEqual(resolve(reverse('portfolio_detail', kwargs={'pk': 1})).func.view_class, views.PortfolioDetailView)
        self.assertEqual(resolve(reverse('portfolio_update', kwargs={'pk': 1})).func.view_class, views.PortfolioUpdateView)
        self.assertEqual(resolve(reverse('portfolio_delete', kwargs={'pk': 1})).func.view_class, views.PortfolioDeleteView)

        self.assertEqual(resolve(reverse('portfolio_item_list', kwargs={'portfolio_pk': 1})).func.view_class, views.PortfolioItemListView)
        self.assertEqual(resolve(reverse('portfolio_item_create', kwargs={'portfolio_pk': 1})).func.view_class, views.PortfolioItemCreateView)
        self.assertEqual(resolve(reverse('portfolio_item_detail', kwargs={'pk': 1})).func.view_class, views.PortfolioItemDetailView)
        self.assertEqual(resolve(reverse('portfolio_item_update', kwargs={'pk': 1})).func.view_class, views.PortfolioItemUpdateView)
        self.assertEqual(resolve(reverse('portfolio_item_delete', kwargs={'pk': 1})).func.view_class, views.PortfolioItemDeleteView)

        self.assertEqual(resolve(reverse('portfolio_attachment_list', kwargs={'portfolio_item_pk': 1})).func.view_class, views.PortfolioAttachmentListView)
        self.assertEqual(resolve(reverse('portfolio_attachment_create', kwargs={'portfolio_item_pk': 1})).func.view_class, views.PortfolioAttachmentCreateView)
        self.assertEqual(resolve(reverse('portfolio_attachment_detail', kwargs={'pk': 1})).func.view_class, views.PortfolioAttachmentDetailView)
        self.assertEqual(resolve(reverse('portfolio_attachment_update', kwargs={'pk': 1})).func.view_class, views.PortfolioAttachmentUpdateView)
        self.assertEqual(resolve(reverse('portfolio_attachment_delete', kwargs={'pk': 1})).func.view_class, views.PortfolioAttachmentDeleteView)