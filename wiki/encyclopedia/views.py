import random
from django.shortcuts import render, redirect
from markdown2 import Markdown
from . import util
from django import forms


class CreateForm(forms.Form):
    title = forms.CharField(widget=forms.TextInput(attrs={'placeholder':'Title', 'name':'title', 'style':'width: 80vw;'}))
    body = forms.CharField(widget=forms.Textarea(attrs={'name':'body', 'placeholder':'Wiki Content', 'rows':10, 'style':'width: 80vw; height:80vh;'}))

class SearchBar(forms.Form):
    entry_title = forms.CharField(widget=forms.TextInput(attrs={'placeholder':'Search Encyclopedia', 'name':'search_entry'}))

class EditEntry(forms.Form):
    body = forms.CharField(widget=forms.Textarea(attrs={'name':'body', 'placeholder':'Wiki Content', 'rows':10, 'style':'width: 80vw; height:80vh;'}))


def index(request):
    if request.method == "POST": #POST METHOD PART
        search = SearchBar(request.POST)
        substring_resutls = []
        if search.is_valid():
            entry_title = search.cleaned_data['entry_title']
            for i in util.list_entries():
                if entry_title.lower() == i.lower():
                    return redirect('ency:entry', name=i)
                if entry_title.lower() in i.lower():
                    substring_resutls.append(i)
            if substring_resutls:
                return render(request, "encyclopedia/searchResults.html", {
                    "result": substring_resutls,
                    "search": SearchBar()
                })
            else:
                return render(request, "encyclopedia/pageNotFound.html", {
                    "name": entry_title,
                    "search": SearchBar()
                })  
            
    else: #GET METHOD PART
        return render(request, "encyclopedia/index.html", {
            "entries": util.list_entries(),
            "search": SearchBar()
        })

    

def entry(request, name):
    md = Markdown()
    pageGet = util.get_entry(name)
    if pageGet is None:
        return render(request, "encyclopedia/pageNotFound.html", {
            "name": name,
            "search": SearchBar()
        })
    
    else:
        page = md.convert(pageGet)
        return render(request, "encyclopedia/entry.html", {
            "entries": page,
            "name": name,
            "search": SearchBar()
        })
    

def edit(request, title): 
    if request.method == "POST":
        editor = EditEntry(request.POST)
        if editor.is_valid():
            edit_body = editor.cleaned_data["body"]
            util.save_entry(title, edit_body)
            return redirect('ency:entry', name=title)
    else:
        body = util.get_entry(title)
        if body is None:
            return render(request, "encyclopedia/pageNotFound.html", {
                "name":title,
                "search":SearchBar()
            })
        
        return render(request, "encyclopedia/edit.html", {
            "form" :EditEntry(initial={'body': body}),
            "title" : title,
            "search": SearchBar()
        })


def create(request):
    if request.method == "POST":
        form = CreateForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data['title']
            body = form.cleaned_data['body']

            for i in util.list_entries():
                if i.lower() == title.lower():
                    return render(request, "encyclopedia/create.html", {
                        "form": form, #to keep the form filled and not reset
                        "error": "Title for this entry already exist"
                    })
                
            util.save_entry(title, body)
            return redirect('ency:entry', name=title) #redirect to the page that was just made
        
        else:
            return render(request, "encyclopeida/create.html", {
                "form": form
            })
    else: #happens when user visits /create page "GET"
        return render(request, "encyclopedia/create.html", {
            "form": CreateForm(),
            "search": SearchBar()
        })


def random_entry(request):
    entries = util.list_entries()
    rand_entry = random.choice(entries)
    return redirect('ency:entry', name=rand_entry)