from django.urls import path
from . import views

urlpatterns = [
    path('forums/', views.ForumListView.as_view(), name='forum_list'),
    path('forums/<int:pk>/', views.ForumDetailView.as_view(), name='forum_detail'),
    path('forums/create/', views.ForumCreateView.as_view(), name='forum_create'),
    path('forums/<int:pk>/update/', views.ForumUpdateView.as_view(), name='forum_update'),
    path('forums/<int:pk>/delete/', views.ForumDeleteView.as_view(), name='forum_delete'),
    path('forums/<int:forum_pk>/comments/', views.CommentListView.as_view(), name='comment_list'),
    path('forums/<int:forum_pk>/comments/create/', views.CommentCreateView.as_view(), name='comment_create'),


    path('grades/', views.GradeListView.as_view(), name='grade_list'),
    path('grades/create/', views.GradeCreateView.as_view(), name='grade_create'),
    path('grades/<int:pk>/update/', views.GradeUpdateView.as_view(), name='grade_update'),
    path('grades/<int:pk>/delete/', views.GradeDeleteView.as_view(), name='grade_delete'),


    path('events/', views.EventListView.as_view(), name='event_list'),
    path('events/<int:pk>/', views.EventDetailView.as_view(), name='event_detail'),
    path('events/create/', views.EventCreateView.as_view(), name='event_create'),
    path('events/<int:pk>/update/', views.EventUpdateView.as_view(), name='event_update'),
    path('events/<int:pk>/delete/', views.EventDeleteView.as_view(), name='event_delete'),


    path('announcements/', views.AnnouncementListView.as_view(), name='announcement_list'),
    path('announcements/create/', views.AnnouncementCreateView.as_view(), name='announcement_create'),
    path('announcements/<int:pk>/update/', views.AnnouncementUpdateView.as_view(), name='announcement_update'),
    path('announcements/<int:pk>/delete/', views.AnnouncementDeleteView.as_view(), name='announcement_delete'),


    path('surveys/', views.SurveyListView.as_view(), name='survey_list'),
    path('surveys/create/', views.SurveyCreateView.as_view(), name='survey_create'),
    path('surveys/<int:pk>/', views.SurveyDetailView.as_view(), name='survey_detail'),
    path('surveys/<int:pk>/update/', views.SurveyUpdateView.as_view(), name='survey_update'),
    path('surveys/<int:pk>/delete/', views.SurveyDeleteView.as_view(), name='survey_delete'),
    path('surveys/<int:survey_pk>/submit/', views.SurveySubmissionCreateView.as_view(), name='survey_submit'),
    path('surveys/<int:pk>/results/', views.SurveyResultsView.as_view(), name='survey_results'),

    path('surveys/<int:survey_pk>/pages/create/', views.SurveyPageCreateView.as_view(), name='survey_page_create'),
    path('survey-pages/<int:pk>/update/', views.SurveyPageUpdateView.as_view(), name='survey_page_update'),
    path('survey-pages/<int:pk>/delete/', views.SurveyPageDeleteView.as_view(), name='survey_page_delete'),
    path('survey-pages/<int:page_pk>/answers/create/', views.SurveyAnswerCreateView.as_view(), name='survey_answer_create'),
    path('survey-answers/<int:pk>/update/', views.SurveyAnswerUpdateView.as_view(), name='survey_answer_update'),
    path('survey-answers/<int:pk>/delete/', views.SurveyAnswerDeleteView.as_view(), name='survey_answer_delete'),


    path('polls/', views.PollListView.as_view(), name='poll_list'),
    path('polls/create/', views.PollCreateView.as_view(), name='poll_create'),
    path('polls/<int:pk>/', views.PollDetailView.as_view(), name='poll_detail'),
    path('polls/<int:pk>/update/', views.PollUpdateView.as_view(), name='poll_update'),
    path('polls/<int:pk>/delete/', views.PollDeleteView.as_view(), name='poll_delete'),
    path('polls/<int:poll_pk>/vote/', views.VoteCreateView.as_view(), name='poll_vote'),
    path('polls/<int:pk>/results/', views.PollResultsView.as_view(), name='poll_results'),

    path('polls/<int:poll_pk>/options/', views.PollOptionListView.as_view(), name='poll_option_list'),
    path('polls/<int:poll_pk>/options/create/', views.PollOptionCreateView.as_view(), name='poll_option_create'),
    path('poll-options/<int:pk>/update/', views.PollOptionUpdateView.as_view(), name='poll_option_update'),
    path('poll-options/<int:pk>/delete/', views.PollOptionDeleteView.as_view(), name='poll_option_delete'),


    path('users/<int:user_pk>/gallery/', views.GalleryItemListView.as_view(), name='gallery_list'),
    path('gallery/create/', views.GalleryItemCreateView.as_view(), name='gallery_create'),
    path('gallery/<int:pk>/', views.GalleryItemDetailView.as_view(), name='gallery_detail'),
    path('gallery/<int:pk>/update/', views.GalleryItemUpdateView.as_view(), name='gallery_update'),
    path('gallery/<int:pk>/delete/', views.GalleryItemDeleteView.as_view(), name='gallery_delete'),


    path('users/<int:user_pk>/materials/', views.MaterialListView.as_view(), name='material_list'),
    path('materials/create/', views.MaterialCreateView.as_view(), name='material_create'),
    path('materials/<int:pk>/', views.MaterialDetailView.as_view(), name='material_detail'),
    path('materials/<int:pk>/update/', views.MaterialUpdateView.as_view(), name='material_update'),
    path('materials/<int:pk>/delete/', views.MaterialDeleteView.as_view(), name='material_delete'),

    path('materials/<int:material_pk>/attachments/', views.MaterialAttachmentListView.as_view(), name='material_attachment_list'),
    path('materials/<int:material_pk>/attachments/create/', views.MaterialAttachmentCreateView.as_view(), name='material_attachment_create'),
    path('material-attachments/<int:pk>/', views.MaterialAttachmentDetailView.as_view(), name='material_attachment_detail'),
    path('material-attachments/<int:pk>/update/', views.MaterialAttachmentUpdateView.as_view(), name='material_attachment_update'),
    path('material-attachments/<int:pk>/delete/', views.MaterialAttachmentDeleteView.as_view(), name='material_attachment_delete'),


    path('portfolio/create/', views.PortfolioCreateView.as_view(), name='portfolio_create'),
    path('portfolio/<int:pk>/', views.PortfolioDetailView.as_view(), name='portfolio_detail'),
    path('portfolio/<int:pk>/update/', views.PortfolioUpdateView.as_view(), name='portfolio_update'),
    path('portfolio/<int:pk>/delete/', views.PortfolioDeleteView.as_view(), name='portfolio_delete'),

    path('portfolio/<int:portfolio_pk>/items/', views.PortfolioItemListView.as_view(), name='portfolio_item_list'),
    path('portfolio/<int:portfolio_pk>/items/create/', views.PortfolioItemCreateView.as_view(), name='portfolio_item_create'),
    path('portfolio-items/<int:pk>/', views.PortfolioItemDetailView.as_view(), name='portfolio_item_detail'),
    path('portfolio-items/<int:pk>/update/', views.PortfolioItemUpdateView.as_view(), name='portfolio_item_update'),
    path('portfolio-items/<int:pk>/delete/', views.PortfolioItemDeleteView.as_view(), name='portfolio_item_delete'),

    path('portfolio-items/<int:portfolio_item_pk>/attachments/', views.PortfolioAttachmentListView.as_view(), name='portfolio_attachment_list'),
    path('portfolio-items/<int:portfolio_item_pk>/attachments/create/', views.PortfolioAttachmentCreateView.as_view(), name='portfolio_attachment_create'),
    path('portfolio-attachments/<int:pk>/', views.PortfolioAttachmentDetailView.as_view(), name='portfolio_attachment_detail'),
    path('portfolio-attachments/<int:pk>/update/', views.PortfolioAttachmentUpdateView.as_view(), name='portfolio_attachment_update'),
    path('portfolio-attachments/<int:pk>/delete/', views.PortfolioAttachmentDeleteView.as_view(), name='portfolio_attachment_delete'),
]
