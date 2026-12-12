from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.password_validation import validate_password
from django.db import connection
from django.core.exceptions import ValidationError
from datetime import date, datetime, timedelta
import time
import logging
from .models import Task, CustomUser

# Flaw 5
# Logger has not been defined
# Fix to flaw 5, define logger. The actual logs are defined in the functions.
#logger = logging.getLogger("todoapp")

# login_view makes authentication and logs user in.
# If the login is successful, user is redirected to the actual app
# The flawed version only checks, if the given username and password match.
# When flaw 4 is fixed, failed login attempts are tracked, and after three 
# fails account is temporarily locked.
# When flaw 5 is fixed, both failed and successful logins are logged
def login_view(request):
    # Flaw 4 fix
    #attempts = request.session.get("login_attempts", 0)
    #locked_until = request.session.get("locked_until")

    #If account is locked and time has not passed, give an error message.
    #if locked_until and time.time() < locked_until:
        # Flaw 5 fix
        # Log retrying before time has passed
        #logger.warning(f"Access temporarily locked, retried logging in")
        #return render(request, "login.html", {"error": "Access temporarily locked."})

    #Reset counter when the time has passed
    #if locked_until and time.time() >= locked_until:
        #request.session["login_attempts"] = 0
        #request.session["locked_until"] = None

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = CustomUser.objects.filter(username=username).first()

        # Part of flaw 2 
        # The actual flaw 2 happens in new_user function. Depending on whether flaw 2 exists or is fixed,
        # the password check has to work accordingly. 
        if not user and not user.password == password: # for flawed version
        # Part of flaw 2 fix
        #if not user or not check_password(password, user.password): #for fixed version
            # Flaw 5 fix
            # Log failed login attempt for security logging and monitoring
            #logger.warning(f"Failed login attempt for username {username}")
            
            # Flaw 4 fix
            # Keep track of failed logins 
            #request.session["login_attempts"] = attempts + 1
            # After third consecutive fail, lock account for 15 minutes
            #if request.session["login_attempts"] >= 3:
                #request.session["locked_until"] = (datetime.now() + timedelta(minutes=15)).timestamp()
                # Flaw 5 fix
                # Log temporary locking
                #logger.warning(f"Access temporarily locked")
                #return render(request, "login.html", {"error": "Access temporarily locked."})

            # If username and password do not match, return an error
            return render(request, "login.html", {"error": "Invalid username or password"}
            )

        #Login succesful
        request.session.cycle_key()

        # Flaw 4 fix. Reset counter.
        #request.session["login_attempts"] = 0
        #request.session["locked_until"] = None

        # Set user id and username to session
        request.session["user_id"] = user.id
        request.session["username"] = user.username
        
        # Flaw 5 fix
        # Log succesful login for security logging and monitoring
        #logger.info(f"User '{username}' logged in successfully")

        return redirect("/todoapp/")

    return render(request, "login.html")

# logout_view handles the logout, destroys the session and redirects user back to front page
# When flaw 5 is fixed, logout is also logged
@require_POST
def logout_view(request):
    if request.method == "POST":
        # Flaw 5 fix
        # Log successful logout for security logging and monitoring
        #username = request.session["username"]
        #logger.info(f"User '{username}' logged out")

        request.session.flush()
        return redirect("/")

# search function returns user's tasks which title contains the search works
# Flawed version makes unsafe query and makes injection possible
# Fixed version uses Djangos ORM, which parameterizes queries
def search(request):
    if "user_id" not in request.session:
        return redirect("/")

    q = request.GET.get("q", "")
    current_user_id = request.session["user_id"]

    # Flaw 3
    # User input is directly inserted into a SQL query without any checks.
    query = f"SELECT id FROM todoapp_task WHERE owner_id = {current_user_id} AND title LIKE '%{q}%'"

    with connection.cursor() as cursor:
        cursor.execute(query)
        ids = [row[0] for row in cursor.fetchall()]

    tasks = Task.objects.filter(id__in=ids)

    # Flaw 3 fix
    # Django ORM parameterizes queries which prevents SQL injection
    #tasks = Task.objects.filter(
    #    owner_id=current_user_id,
    #    title__icontains=q)

    return render(
        request, "search.html", {"tasks": tasks, "query": q})

# index function gets user's open and finished tasks and renders index.html with them
def index(request):
    if "user_id" not in request.session:
        return redirect("/")
    
    current_user = CustomUser.objects.get(id=request.session["user_id"])

    open = Task.objects.filter(owner_id=request.session["user_id"], status=False)
    done = Task.objects.filter(owner_id=request.session["user_id"], status=True)
    
    return render(request, 'index.html', {'open': open, 'done': done, 'user' : current_user})

# detail function gets one task by id and renders detail.html using that task's data
# Flawed version shows info to any logged user
# Fixed version only shows the data, if it is user's own task
def detail(request, task_id):
    if "user_id" not in request.session:
        return redirect("/")

    task = get_object_or_404(Task, id=task_id)

    current_user = CustomUser.objects.get(id=request.session["user_id"])
    
    # Flaw 1
    # It is not checked, if the task belongs to current user. User can access someone else's task by url
    # Flaw 1 fix
    # Check, if the task owner and current user are same. Give an error, if they do not match
    #if task.owner != current_user:
        # Flaw 5 fix, requires that also flaw 1 in this function is fixed. Log unauthorized attempt to access task
        #logger.warning(f"User '{current_user.username}' attempted to access task {task_id} owned by {task.owner.username}")

        # In a production user should be redirected somewhere instead of showing an error message.
        # However, for the sake of demonstration an error message is used.
        #return render(request, "error.html", {"user" : current_user}, status=403)

    return render(request, "detail.html", {"task": task, "user" : current_user})

# change_status changes the status of the given task from open to done or from done to open
# Flawed version allows any logged user to make the change
# Fixed version allows only the owner to change the status
@require_POST
def change_status(request, task_id):
    if "user_id" not in request.session:
        return redirect("/")

    task = get_object_or_404(Task, id=task_id)

    # Flaw 1
    # It is not checked, if the task belongs to current user. User can access someone else's task by url
    # Flaw 1 fix
    # Check, if the task owner and current user are same. Give an error, if they do not match
    #current_user = CustomUser.objects.get(id=request.session["user_id"])
    #if task.owner != current_user:
    #    return render(request, "error.html", {"user" : current_user}, status=403)

    if task.status == True:
        task.status = False
    else:
        task.status = True

    task.save()

    return redirect(request.POST.get("next", "index"))

# delete function deletes the given task
# User is then redirected back to front page 
# Flawed version allows any logged user to delete anyones task and
# deleting is not logged
# When flaw 1 is fixed, only the owner of the task can delete it
# When flaw 5 is fixed, deletion is logged
@require_POST
def delete(request, task_id):
    if "user_id" not in request.session:
        return redirect("/")

    task = get_object_or_404(Task, id=task_id)
    current_user = CustomUser.objects.get(id=request.session["user_id"])

    # Flaw 1
    # It is not checked, if the task belongs to current user. User can access someone else's task by url
    # Flaw 1 fix
    # Check, if the task owner and current user are same. Give an error, if they do not match
    #current_user = CustomUser.objects.get(id=request.session["user_id"])
    #if task.owner != current_user:
    #    return render(request, "error.html", status=403)

    # Flaw 5 fix. Log deleting task
    #logger.info(f"User '{current_user.username}' deleted task {task_id} owned by {task.owner.username}")
        
    task.delete()

    return redirect("index")

# new_task creates new data objects and saves them to database
# User is then redirected back to front page
# Some very basic input validation is done. For an actual production app there probably should be more.
def new_task(request):
    if "user_id" not in request.session:
        return redirect("/")

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        deadline = request.POST.get("deadline", "")
        description = request.POST.get("description", "")

        if not title:
            return render(request, "add_task.html", {"error": "Title is required"})

        if len(title) > 100:
            return render(request, "add_task.html", {"error": "Title cannot exceed 100 characters"})

        if len(description) > 5000:
            return render(request, "add_task.html", {"error": "Description is too long"})

        # Set default value, if proper date is not given
        try:
            deadline = date.fromisoformat(deadline)
        except ValueError, TypeError:
            deadline = date(2030, 12, 31)

        current_user = CustomUser.objects.get(id=request.session["user_id"])

        Task.objects.create(
            owner=current_user,
            title=title,
            description=description,
            deadline=deadline
        )

        return redirect("index")

    return render(request, "add_task.html")

# new_user creates a new user and saves it to a database
# Flawed version stores passwords as plain text. Fix to flaw 2 hashes them properly
# Flawed version accepts very weak passwords. Fix to flaw 4 is to validate password before accepting it
# Flawed version does not log creating new users. Fix to flaw 5 is to log the event
def new_user(request):
    if request.method == "POST":
        message = ""
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")

        user = CustomUser.objects.filter(username=username).first()

        if user:
            return render(request, "new_user.html", {"error": "Username exists already"})

        if not username or not password:
            return render(request, "new_user.html", {"error": "Username and password are required"})

        if len(username) > 50:
            return render(request, "new_user.html", {"error": "Username is too long"})

        # Flaw 4 fix
        # Use Django's password validation to require stronger passwords.
        # Validation settings are set in settings.py. Currently default settings are used
        #try:
        #    validate_password(password)
        #except ValidationError as errors:
        #    error = errors.messages
        #    return render(request, "new_user.html", {"error": error})

        CustomUser.objects.create(
            username = username,
            #Flaw 2: Password is stored as a plain text
            password = password
            #Flaw 2 fix: Hash passwords. To fix the flaw, also the password check in login_view has to be changed.
            #password = make_password(password)
        )

        message = f"User {username} was created"

        # Flaw 5. Log new user creation for security logging and monitoring.
        #logger.info(f"New user '{username}' created")

        return render(request, "new_user.html", {"message": message})

    return render(request, "new_user.html")