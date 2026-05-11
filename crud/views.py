from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from .models import Genders, Users
from django.contrib.auth.hashers import make_password
from django.core.paginator import Paginator # this is for pagination abd search function.


# Create your views here.

def gender_list(request):
    try:
        genders = Genders.objects.all()
        data = {'genders': genders}
        return render(request, 'gender/GendersList.html', data)
    except Exception as e:
        return HttpResponse(f'Error occurred during load genders: {e}')

def add_gender(request):
    try:
        if request.method == 'POST':
            gender = request.POST.get('gender')
            Genders.objects.create(gender=gender).save()
            messages.success(request, 'Gender added successfully!')
            return redirect('/gender/list')
        else:
            return render(request, 'gender/AddGender.html')
    except Exception as e:
        return HttpResponse(f'Error occurred during add gender: {e}')

def edit_gender(request, genderId):
    try:
        genderObj = Genders.objects.get(pk=genderId)
        if request.method == 'POST':
            gender = request.POST.get('gender')
            genderObj.gender = gender
            genderObj.save()
            messages.success(request, 'Gender updated successfully!')

        data = {'gender': genderObj}
        return render(request, 'gender/EditGender.html', data)
    except Exception as e:
        return HttpResponse(f'Error occurred during edit gender: {e}')

def delete_gender(request, genderId):
    try:
        genderObj = Genders.objects.get(pk=genderId)
        if request.method == 'POST':
            genderObj.delete()
            messages.success(request, 'Gender deleted successfully!')
            return redirect('/gender/list')

        data = {'gender': genderObj}
        return render(request, 'gender/DeleteGender.html', data)
    except Exception as e:
        return HttpResponse(f'Error occurred during delete gender: {e}')

def user_list(request):
    try:
        # this is for seacrh functionality
        search_query = request.GET.get('search', '')
        if search_query:
            userObj = Users.objects.select_related('gender').filter(full_name__icontains=search_query)
        else:
            userObj = Users.objects.select_related('gender')

        # --- ADDED: sorting functionality ---
        sort = request.GET.get('sort', '')
        if sort == 'alpha':
            userObj = userObj.order_by('full_name')
        elif sort == 'birthdate':
            userObj = userObj.order_by('birth_date')
        elif sort == 'date_added':
            userObj = userObj.order_by('created_at')
        # -------------------------------------

        # this one is for pagination. 15 users per page only
        paginator = Paginator(userObj, 15)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        data = { # this is for sending the user list and search data to the user list
            'users': page_obj, # we changed userObj to page_obj so the list is split into pages for pagination
            'page_obj': page_obj,
            'search_query': search_query, # this sends the search text back so the box isn't empty
            'sort': sort, # --- ADDED: sends active sort back to template for highlighting ---
        }
        return render(request, 'user/UsersList.html', data)
    except Exception as e:
        return HttpResponse(f'Error occurred during load users: {e}')

def add_user(request):
    try:
        if request.method == 'POST':
            fullName = request.POST.get('full_name')
            gender = request.POST.get('gender')
            birthDate = request.POST.get('birth_date')
            address = request.POST.get('address')
            contactNumber = request.POST.get('contact_number')
            email = request.POST.get('email')
            username = request.POST.get('username')
            password = request.POST.get('password')
            confirmPassword = request.POST.get('confirm_password')

            genderObj = Genders.objects.all()
            data = {'genders': genderObj}

            # this check validation requirements to fill the blank fields
            if not fullName or not gender or not birthDate or not address or not contactNumber or not username or not password or not confirmPassword:
                messages.error(request, 'Please fill in all required fields.')
                return render(request, 'user/AddUser.html', data)
            

            # this checks the duplicate username, if there is a duplicate it won't save and will return a toast error message
            if Users.objects.filter(username=username).exists():
                messages.error(request, 'Username is already taken. Please choose a different one.')
                return render(request, 'user/AddUser.html', data)

            # this checks if password is match (note: != is not equal) and will return a toast error message
            if password != confirmPassword:
                messages.error(request, 'Passwords do not match. Please try again.')
                return render(request, 'user/AddUser.html', data)

            # this checks if the photo is uploaded and saves it
            profile_picture = request.FILES.get('profile_picture')

            newUser = Users.objects.create(
                full_name=fullName,
                gender=Genders.objects.get(pk=gender),
                birth_date=birthDate,
                address=address,
                contact_number=contactNumber,
                email=email,
                username=username,
                password=make_password(password)
            )

            # this is for saving a profile picture if posted
            if profile_picture:
                newUser.profile_picture = profile_picture
                newUser.save()

            messages.success(request, 'User added successfully!')
            return redirect('/user/add')
        else:
            genderObj = Genders.objects.all()
            data = {'genders': genderObj}
            return render(request, 'user/AddUser.html', data)
    except Exception as e:
        return HttpResponse(f'Error occurred during add user: {e}')

def edit_user(request, userId):
    try:
        userObj = Users.objects.select_related('gender').get(pk=userId)
        genderObj = Genders.objects.all()

        if request.method == 'POST':
            fullName = request.POST.get('full_name')
            gender = request.POST.get('gender')
            birthDate = request.POST.get('birth_date')
            address = request.POST.get('address')
            contactNumber = request.POST.get('contact_number')
            email = request.POST.get('email')
            username = request.POST.get('username')
            password = request.POST.get('password')
            confirmPassword = request.POST.get('confirm_password')

            data = {'user': userObj, 'genders': genderObj}

            # this check validation requirements to fill the blank fields
            if not fullName or not gender or not birthDate or not address or not contactNumber or not username:
                messages.error(request, 'Please fill in all required fields.')
                return render(request, 'user/EditUser.html', data)

            # this checks the duplicate username, if there is a duplicate it won't save and will return a toast error message
            if Users.objects.filter(username=username).exclude(pk=userId).exists():
                messages.error(request, 'Username is already taken. Please choose a different one.')
                return render(request, 'user/EditUser.html', data)

            # this checks if the replaced pssword is match, if not it wont save the new password and will return a toast error message
            if password:
                if password != confirmPassword:
                    messages.error(request, 'Passwords do not match. Please try again.')
                    return render(request, 'user/EditUser.html', data)
                userObj.password = make_password(password)

            userObj.full_name = fullName
            userObj.gender = Genders.objects.get(pk=gender)
            userObj.birth_date = birthDate
            userObj.address = address
            userObj.contact_number = contactNumber
            userObj.email = email
            userObj.username = username

            # this is for changing the profile picture
            new_picture = request.FILES.get('profile_picture')
            if new_picture:
                userObj.profile_picture = new_picture

            userObj.save()

            messages.success(request, 'User updated successfully!')

        data = {'user': userObj, 'genders': genderObj}
        return render(request, 'user/EditUser.html', data)

    except Exception as e:
        return HttpResponse(f'Error occurred during edit user: {e}')


def delete_user(request, userId):
    try:
        userObj = Users.objects.get(pk=userId)

        if request.method == 'POST':
            userObj.delete()
            messages.success(request, 'User deleted successfully!')
            return redirect('/user/list')

        data = {'user': userObj}
        return render(request, 'user/DeleteUser.html', data)

    except Exception as e:
        return HttpResponse(f'Error occurred during delete user: {e}')