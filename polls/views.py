from django.shortcuts import render, get_object_or_404, redirect
from .models import Poll, Choice, Vote
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
import json
from django.shortcuts import render, get_object_or_404
from .models import Poll

# -------------------------
# Poll list view
# -------------------------
def poll_list(request):
    polls = Poll.objects.all()
    return render(request, 'polls/poll_list.html', {'polls': polls})

# -------------------------
# Poll detail view
# -------------------------
def poll_detail(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id)
    user_vote = None
    if request.user.is_authenticated:
        user_vote = Vote.objects.filter(user=request.user, poll=poll).first()
    return render(request, 'polls/poll_detail.html', {'poll': poll, 'user_vote': user_vote})

# -------------------------
# Voting view
# -------------------------
def vote(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id)
    if not request.user.is_authenticated:
        return redirect('login')

    try:
        selected_choice = poll.choices.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        return render(request, 'polls/poll_detail.html', {
            'poll': poll,
            'error_message': "You didn't select a choice.",
            'user_vote': None
        })
    else:
        Vote.objects.create(user=request.user, poll=poll, choice=selected_choice)
        return redirect('polls:poll_detail', poll_id=poll.id)

# -------------------------
# Results view
# -------------------------
def results(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id)

    # Prepare labels and data for Chart.js
    labels = [choice.text for choice in poll.choices.all()]
    data = [choice.votes.count() for choice in poll.choices.all()]

    context = {
        'poll': poll,
        'labels_json': json.dumps(labels),
        'data_json': json.dumps(data),
    }
    return render(request, 'polls/poll_results.html', context)

# -------------------------
# User registration view
# -------------------------
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('polls:poll_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})
