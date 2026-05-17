import random

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages

from .models import Ticket, Draw, WinningResult
from .forms import ManualTicketForm


def home(request):
    latest_draw = Draw.objects.order_by('-round_number').first()
    return render(request, 'lotto/home.html', {
        'latest_draw': latest_draw
    })


@login_required
def buy_ticket(request):
    if request.method == 'POST':
        purchase_type = request.POST.get('purchase_type')

        if purchase_type == 'auto':
            numbers = random.sample(range(1, 46), 6)
            numbers.sort()
            numbers_text = ",".join(map(str, numbers))

            Ticket.objects.create(
                user=request.user,
                numbers=numbers_text,
                purchase_type='auto'
            )

            messages.success(request, f"자동 복권 구매 완료: {numbers_text}")
            return redirect('lotto:my_tickets')

        elif purchase_type == 'manual':
            form = ManualTicketForm(request.POST)

            if form.is_valid():
                Ticket.objects.create(
                    user=request.user,
                    numbers=form.cleaned_data['numbers'],
                    purchase_type='manual'
                )
                messages.success(request, "수동 복권 구매 완료")
                return redirect('lotto:my_tickets')
        else:
            form = ManualTicketForm()
    else:
        form = ManualTicketForm()

    return render(request, 'lotto/buy.html', {
        'form': form
    })


@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'lotto/my_tickets.html', {
        'tickets': tickets
    })


@login_required
def check_result(request):
    latest_draw = Draw.objects.order_by('-round_number').first()

    if latest_draw is None:
        messages.warning(request, "아직 추첨 결과가 없습니다.")
        return redirect('lotto:home')

    tickets = Ticket.objects.filter(user=request.user)
    results = []

    winning_numbers = set(latest_draw.winning_number_list())
    bonus_number = latest_draw.bonus_number

    for ticket in tickets:
        ticket_numbers = set(ticket.number_list())
        match_count = len(ticket_numbers & winning_numbers)
        bonus_match = bonus_number in ticket_numbers

        if match_count == 6:
            rank = "1등"
        elif match_count == 5 and bonus_match:
            rank = "2등"
        elif match_count == 5:
            rank = "3등"
        elif match_count == 4:
            rank = "4등"
        elif match_count == 3:
            rank = "5등"
        else:
            rank = "낙첨"

        result, created = WinningResult.objects.get_or_create(
            ticket=ticket,
            draw=latest_draw,
            defaults={
                'match_count': match_count,
                'bonus_match': bonus_match,
                'rank': rank
            }
        )

        results.append(result)

    return render(request, 'lotto/check.html', {
        'draw': latest_draw,
        'results': results
    })


def is_admin(user):
    return user.is_staff


@user_passes_test(is_admin)
def admin_dashboard(request):
    ticket_count = Ticket.objects.count()
    draw_count = Draw.objects.count()
    result_count = WinningResult.objects.count()

    return render(request, 'lotto/admin_dashboard.html', {
        'ticket_count': ticket_count,
        'draw_count': draw_count,
        'result_count': result_count
    })


@user_passes_test(is_admin)
def draw_lotto(request):
    if request.method == 'POST':
        latest_draw = Draw.objects.order_by('-round_number').first()

        if latest_draw:
            round_number = latest_draw.round_number + 1
        else:
            round_number = 1

        winning_numbers = random.sample(range(1, 46), 6)
        winning_numbers.sort()

        remaining_numbers = list(set(range(1, 46)) - set(winning_numbers))
        bonus_number = random.choice(remaining_numbers)

        draw = Draw.objects.create(
            round_number=round_number,
            winning_numbers=",".join(map(str, winning_numbers)),
            bonus_number=bonus_number
        )

        messages.success(
            request,
            f"{round_number}회차 추첨 완료: {draw.winning_numbers} + 보너스 {bonus_number}"
        )

        return redirect('lotto:admin_dashboard')

    return render(request, 'lotto/draw.html')


@user_passes_test(is_admin)
def winners(request):
    results = WinningResult.objects.select_related(
        'ticket',
        'draw',
        'ticket__user'
    ).order_by('-checked_at')

    return render(request, 'lotto/winners.html', {
        'results': results
    })