from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from utils.permissions import IsHelper, IsAdmin
from .models import Review
from .serializers import ReviewSerializer, ReviewResponseSerializer


class CreateReviewView(generics.CreateAPIView):
    """POST /api/reviews/"""
    serializer_class   = ReviewSerializer
    permission_classes = [IsAuthenticated]


class HelperReviewListView(generics.ListAPIView):
    """GET /api/reviews/helper/<id>/"""
    serializer_class   = ReviewSerializer
    permission_classes = []

    def get_queryset(self):
        return Review.objects.filter(helper_id=self.kwargs['id']).select_related('reviewer')


class FamilyReviewListView(generics.ListAPIView):
    """GET /api/reviews/family/<id>/"""
    serializer_class   = ReviewSerializer
    permission_classes = []

    def get_queryset(self):
        return Review.objects.filter(reviewer_id=self.kwargs['id']).select_related('reviewer')


class ReviewResponseView(APIView):
    """POST /api/reviews/<id>/response/  — helper only"""
    permission_classes = [IsAuthenticated, IsHelper]

    def post(self, request, id):
        serializer = ReviewResponseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            review = Review.objects.get(id=id, helper=request.user.helper_profile)
            review.response = serializer.validated_data['response']
            review.save()
            return Response(ReviewSerializer(review).data)
        except Review.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)


class FlagReviewView(APIView):
    """POST /api/reviews/<id>/flag/"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            review = Review.objects.get(id=id)
            review.is_flagged = True
            review.save()
            return Response({'detail': 'Review flagged for moderation.'})
        except Review.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
