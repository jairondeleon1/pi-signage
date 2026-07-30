from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from .models import MediaItem, Playlist, PlaylistItem
from .serializers import MediaItemSerializer, PlaylistItemSerializer, PlaylistSerializer


class MediaItemViewSet(viewsets.ModelViewSet):
    queryset = MediaItem.objects.all()
    serializer_class = MediaItemSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]


class PlaylistViewSet(viewsets.ModelViewSet):
    queryset = Playlist.objects.prefetch_related("items__media_item", "items__template_binding")
    serializer_class = PlaylistSerializer

    @action(detail=True, methods=["post"])
    def reorder(self, request, pk=None):
        """Rewrite every item's `order` in one call from a full ordered list
        of item IDs -- matches how a drag-drop UI naturally submits a new
        order, instead of many individual PATCH requests.
        """
        playlist = self.get_object()
        item_ids = request.data.get("item_ids", [])
        items_by_id = {item.id: item for item in playlist.items.all()}

        if set(item_ids) != set(items_by_id.keys()):
            return Response(
                {"detail": "item_ids must contain exactly the playlist's current item IDs."}, status=400
            )

        for order, item_id in enumerate(item_ids):
            item = items_by_id[item_id]
            if item.order != order:
                PlaylistItem.objects.filter(pk=item.pk).update(order=order)

        playlist.bump_version()

        # self.get_object() prefetched `items` before the .update() calls
        # above, so that cache is now stale -- re-fetch fresh so the
        # response actually reflects the new order, not the old one.
        fresh_playlist = Playlist.objects.prefetch_related("items__media_item", "items__template_binding").get(
            pk=playlist.pk
        )
        return Response(PlaylistSerializer(fresh_playlist).data)


class PlaylistItemViewSet(viewsets.ModelViewSet):
    queryset = PlaylistItem.objects.select_related("media_item", "template_binding")
    serializer_class = PlaylistItemSerializer
