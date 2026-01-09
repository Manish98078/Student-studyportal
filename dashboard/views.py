from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views import generic
from .models import Notes, Homework, Todo
from .forms import NotesForm, HomeworkForm, DashboardForm, TodoForm, ConversionForm, ConversionMassForm, ConversionLengthForm,UserRegistrationForm
from youtubesearchpython import VideosSearch
import requests
import wikipedia

# --- HOME VIEW ---
def home(request):
    return render(request, 'dashboard/home.html')

# --- NOTES VIEWS ---
def notes(request):
    if request.method == "POST":
        form = NotesForm(request.POST)
        if form.is_valid():
            new_note = form.save(commit=False)
            new_note.user = request.user
            new_note.save()
            messages.success(request, f"Notes Added from {request.user.username} Successfully!")
            return redirect('notes')
    else:
        form = NotesForm()
    
    user_notes = Notes.objects.filter(user=request.user)
    context = {'notes': user_notes, 'form': form}
    return render(request, 'dashboard/notes.html', context)

def delete_note(request, pk=None):
    note = get_object_or_404(Notes, id=pk)
    note.delete()
    messages.info(request, "Note Deleted Successfully!")
    return redirect("notes")

class NotesDetailview(generic.DetailView):
    model = Notes
    template_name = "dashboard/notes_detail.html"
    context_object_name = "note"

# --- HOMEWORK VIEWS ---
def homework(request):
    if request.method == "POST":
        form = HomeworkForm(request.POST)
        if form.is_valid():
            try:
                finished = request.POST.get('is_finished')
                finished = True if finished == 'on' else False
            except:
                finished = False
            
            new_homework = Homework(
                user = request.user,
                subject = request.POST['subject'],
                title = request.POST['title'],
                description = request.POST['description'],
                due = request.POST['due'],
                is_finished = finished
            )
            new_homework.save()
            messages.success(request, f'Homework Added from {request.user.username} Successfully!')
            return redirect('homework')
    else:
        form = HomeworkForm()

    user_homework = Homework.objects.filter(user=request.user)
    
    context = {
        'homeworks': user_homework,
        'form': form,
    }
    return render(request, 'dashboard/homework.html', context)

def update_homework(request, pk=None):
    """Toggles the 'finished' status of a homework assignment"""
    homework_item = get_object_or_404(Homework, id=pk)
    if homework_item.is_finished:
        homework_item.is_finished = False
    else:
        homework_item.is_finished = True
    homework_item.save()
    return redirect('homework')

def delete_homework(request, pk=None):
    """Deletes a homework assignment"""
    homework_item = get_object_or_404(Homework, id=pk)
    homework_item.delete()
    messages.info(request, "Homework Deleted Successfully!")
    return redirect("homework")

def youtube(request):
    if request.method == "POST":
        form = DashboardForm(request.POST) # Form with a search field
        text = request.POST['text']
        video = VideosSearch(text, limit=10)
        result_list = []
        for i in video.result()['result']:
            result_dict = {
                'input': text,
                'title': i['title'],
                'duration': i['duration'],
                'thumbnail': i['thumbnails'][0]['url'],
                'channel': i['channel']['name'],
                'link': i['link'],
                'views': i['viewCount']['short'],
                'published': i['publishedTime'],
                'description': i['descriptionSnippet'][0]['text'] if i['descriptionSnippet'] else ""
            }
            result_list.append(result_dict)
        context = {'form': form, 'results': result_list}
        return render(request, 'dashboard/youtube.html', context)
    else:
        form = DashboardForm()
    return render(request, "dashboard/youtube.html", {'form': form})


def todo(request):
    if request.method == "POST":
        form = TodoForm(request.POST) # Make sure TodoForm is imported from .forms
        if form.is_valid():
            try:
                finished = request.POST.get('is_finished')
                finished = True if finished == 'on' else False
            except:
                finished = False
            
            new_todo = Todo(
                user = request.user,
                title = request.POST['title'],
                is_finished = finished
            )
            new_todo.save()
            messages.success(request, f"Todo Added from {request.user.username} Successfully!")
            return redirect('todo')
    else:
        form = TodoForm()

    user_todos = Todo.objects.filter(user=request.user)
    context = {
        'todos': user_todos,
        'form': form, # You MUST pass the form here
    }
    return render(request, 'dashboard/todo.html', context)


def update_todo(request, pk=None):
    todo = get_object_or_404(Todo, id=pk)
    if todo.is_finished:
        todo.is_finished = False
    else:
        todo.is_finished = True
    todo.save()
    return redirect('todo')

def delete_todo(request, pk=None):
    Todo.objects.get(id=pk).delete()
    return redirect('todo')


def books(request):
    if request.method == "POST":
        form = DashboardForm(request.POST)
        text = request.POST['text']
        url = "https://www.googleapis.com/books/v1/volumes?q=" + text
        r = requests.get(url)
        answer = r.json()
        result_list = []
        
        # Loop through the first 10 items in the API response
        for i in range(min(10, len(answer.get('items', [])))):
            volume_info = answer['items'][i].get('volumeInfo', {})
            result_dict = {
                'title': volume_info.get('title'),
                'subtitle': volume_info.get('subtitle'),
                'description': volume_info.get('description'),
                'count': volume_info.get('pageCount'),
                'categories': volume_info.get('categories'),
                'rating': volume_info.get('averageRating'),
                'thumbnail': volume_info.get('imageLinks', {}).get('thumbnail'),
                'preview': volume_info.get('previewLink')
            }
            result_list.append(result_dict)
        
        context = {'form': form, 'results': result_list}
        return render(request, 'dashboard/books.html', context)
    else:
        form = DashboardForm()
    return render(request, "dashboard/books.html", {'form': form})

def dictionary(request):
    if request.method == "POST":
        form = DashboardForm(request.POST)
        text = request.POST['text']
        url = "https://api.dictionaryapi.dev/api/v2/entries/en/"+text
        r = requests.get(url)
        res = r.json()
        
        try:
            phonetics = res[0]['phonetics'][0].get('text', '')
            audio = res[0]['phonetics'][0].get('audio', '')
            definition = res[0]['meanings'][0]['definitions'][0]['definition']
            example = res[0]['meanings'][0]['definitions'][0].get('example', "No example available")
            synonyms = res[0]['meanings'][0]['definitions'][0].get('synonyms', [])
            
            context = {
                'form': form,
                'input': text,
                'phonetics': phonetics,
                'audio': audio,
                'definition': definition,
                'example': example,
                'synonyms': synonyms
            }
        except:
            context = {'form': form, 'error': True}
            
        return render(request, "dashboard/dictionary.html", context)
    else:
        form = DashboardForm()
    return render(request, "dashboard/dictionary.html", {'form': form})



def wiki(request):
    if request.method == 'POST':
        text = request.POST.get('text')
        form = DashboardForm(request.POST)
        
        try:
            # विकिपिडिया पेज खोज्ने प्रयास गर्ने
            search = wikipedia.page(text)
            context = {
                'form': form,
                'title': search.title,
                'link': search.url,
                'details': search.summary
            }
        except wikipedia.exceptions.PageError:
            # यदि पेज फेला परेन भने यो म्यासेज देखाउने
            context = {
                'form': form,
                'error': f"Sorry, the page '{text}' does not match any articles. Try another keyword!"
            }
        except wikipedia.exceptions.DisambiguationError as e:
            # यदि एउटै नामका धेरै पेजहरू छन् भने
            context = {
                'form': form,
                'error': f"The term '{text}' is too broad. Did you mean: {', '.join(e.options[:5])}?"
            }
        except:
            # अन्य कुनै पनि समस्याको लागि
            context = {
                'form': form,
                'error': "Something went wrong. Please try again later."
            }
            
        return render(request, "dashboard/wiki.html", context)
    else:
        form = DashboardForm()
        context = {'form': form}
    return render(request, "dashboard/wiki.html", context)


def conversion(request):
    if request.method == "POST":
        form = ConversionForm(request.POST)
        measurement_type = request.POST.get('measurement')
        answer = ""
        input_status = False
        m_form = None

        if measurement_type:
            input_status = True
            # यदि 'Convert' बटन थिचिएको छ भने मात्र हिसाब गर्ने
            if 'input' in request.POST:
                if measurement_type == 'length':
                    m_form = ConversionLengthForm(request.POST)
                else:
                    m_form = ConversionMassForm(request.POST)
                
                # युजरले इनपुट गरेको भ्यालु र युनिटहरू तान्ने
                first = request.POST.get('measure1')
                second = request.POST.get('measure2')
                val = request.POST.get('input')
                
                # हिसाब गर्ने लजिक
                if input_status and val and float(val) >= 0:
                    input_num = float(val)
                    if measurement_type == 'length':
                        if first == 'yard' and second == 'foot':
                            answer = f'{val} yard = {input_num * 3} foot'
                        elif first == 'foot' and second == 'yard':
                            answer = f'{val} foot = {round(input_num / 3, 2)} yard'
                        elif first == 'meter' and second == 'centimeter':
                            answer = f'{val} meter = {input_num * 100} centimeter'
                        elif first == 'centimeter' and second == 'meter':
                            answer = f'{val} centimeter = {round(input_num / 100, 2)} meter'
                        elif first == second:
                            answer = f'{val} {first} = {val} {second}'
                    
                    elif measurement_type == 'mass':
                        if first == 'pound' and second == 'kilogram':
                            answer = f'{val} pound = {round(input_num * 0.453592, 2)} kilogram'
                        elif first == 'kilogram' and second == 'pound':
                            answer = f'{val} kilogram = {round(input_num * 2.20462, 2)} pound'
                        elif first == second:
                            answer = f'{val} {first} = {val} {second}'
            else:
                # सुरुमा 'Select' बटन थिच्दा खाली फर्म देखाउने
                if measurement_type == 'length':
                    m_form = ConversionLengthForm()
                else:
                    m_form = ConversionMassForm()

            # यो context ब्लक 'if measurement_type' भित्रै हुनुपर्छ
            context = {
                'form': form,
                'm_form': m_form,
                'input': input_status,
                'answer': answer
            }
            return render(request, "dashboard/conversion.html", context)
    
    # यदि GET request हो वा अरु केही समस्या भएमा खाली फर्म देखाउने
    else:
        form = ConversionForm()
        return render(request, "dashboard/conversion.html", {'form': form, 'input': False})
    


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f"Account Created for {username}!!")
            return redirect('login') 
        # If form is NOT valid, it falls through to the render below
    else:
        form = UserRegistrationForm()
    
    # This must be outside the 'else' so that invalid POSTs also render the page
    context = {
        'form': form
    }
    return render(request, "dashboard/register.html", context)



def profile(request):
    homeworks = Homework.objects.filter(is_finished=False, user=request.user)
    todos = Todo.objects.filter(is_finished=False, user=request.user)
    
    if len(homeworks) == 0:
        homework_done = True
    else:
        homework_done = False
        
    if len(todos) == 0:
        todos_done = True
    else:
        todos_done = False
        
    context = {
        'homeworks': homeworks,
        'todos': todos,
        'homework_done': homework_done,
        'todos_done': todos_done,
    }
    
    return render(request, "dashboard/profile.html", context)
