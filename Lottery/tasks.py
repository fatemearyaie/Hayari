import heapq
import random

from celery import shared_task
from django.core.cache import cache
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from Notification.models.notification_models import UserFCMToken, UserNotification
from Notification.tasks import send_firebase_task
from Users.models import CustomUser

from .models import Lottery, LotteryRewards


LOTTERY_LOCK_KEY = "lock:run_active_lottery"
LOTTERY_LOCK_TTL = 55


def _weighted_sample_without_replacement(eligible_iter, k):
    """A-Res weighted reservoir sampling in O(k) memory without replacement."""
    if k <= 0:
        return []
    heap = []
    for user_id, score in eligible_iter:
        if score <= 0:
            continue
        key = random.random() ** (1.0 / float(score))
        if len(heap) < k:
            heapq.heappush(heap, (key, user_id))
        elif key > heap[0][0]:
            heapq.heapreplace(heap, (key, user_id))
    heap.sort(reverse=True)
    return [user_id for _, user_id in heap]


@shared_task
def run_active_lottery():
    if not cache.add(LOTTERY_LOCK_KEY, "1", timeout=LOTTERY_LOCK_TTL):
        return {"status": "locked"}

    try:
        return _execute_active_lottery()
    finally:
        cache.delete(LOTTERY_LOCK_KEY)


def _execute_active_lottery():
    with transaction.atomic():
        lottery = (
            Lottery.objects
            .select_for_update()
            .filter(is_active=True)
            .order_by("-lottery_datetime", "-id")
            .first()
        )

        if not lottery:
            return {"status": "no_active_lottery"}

        if timezone.now() < lottery.lottery_datetime:
            return {"status": "lottery_time_not_reached"}

        rewards = list(
            LotteryRewards.objects
            .select_for_update()
            .filter(lottery=lottery)
            .order_by("place", "id")
        )

        if not rewards:
            lottery.is_active = False
            lottery.save(update_fields=["is_active"])
            return {"status": "no_rewards"}

        eligible_iter = (
            CustomUser.objects
            .filter(is_active=True, month_score__gt=0)
            .values_list("id", "month_score")
            .iterator(chunk_size=1000)
        )

        winners = _weighted_sample_without_replacement(eligible_iter, len(rewards))

        if not winners:
            lottery.is_active = False
            lottery.save(update_fields=["is_active"])
            return {"status": "no_eligible_users"}

        notifications_payloads = []
        assigned_rewards = []

        for reward, user_id in zip(rewards, winners):
            LotteryRewards.objects.filter(id=reward.id).update(user_id=user_id)

            reward.user_id = user_id
            assigned_rewards.append(reward)

            CustomUser.objects.filter(id=user_id).update(
                balance=F("balance") + reward.amount
            )

            title = "برنده قرعه‌کشی"
            description = (
                f"تبریک! شما رتبه {reward.place} را برنده شدید "
                f"و مبلغ {int(reward.amount)} به کیف پول شما اضافه شد."
            )

            UserNotification.objects.create(
                user_id=user_id,
                title=title,
                description=description,
            )

            tokens = list(
                UserFCMToken.objects
                .filter(user_id=user_id)
                .values_list("token", flat=True)
            )

            for token in tokens:
                notifications_payloads.append({
                    "fcm": token,
                    "title": title,
                    "message": description,
                    "type": "lottery_win",
                    "lottery_id": lottery.id,
                    "place": reward.place,
                    "amount": str(reward.amount),
                })

        lottery.is_active = False
        lottery.save(update_fields=["is_active"])

        def send_notifications_after_commit():
            for payload in notifications_payloads:
                send_firebase_task.delay(payload)

        transaction.on_commit(send_notifications_after_commit)

        return {
            "status": "done",
            "lottery_id": lottery.id,
            "winners": winners,
            "assigned_rewards": [
                {
                    "reward_id": reward.id,
                    "place": reward.place,
                    "amount": str(reward.amount),
                    "user_id": reward.user_id,
                }
                for reward in assigned_rewards
            ],
        }