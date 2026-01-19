from tkinter import *
import requests
import random
import threading
from PIL import Image, ImageTk
import io
root = Tk()
root.title('Pokemon App')
root.geometry('800x650')
root.config(bg='#234567')
root.resizable(0,0)

current_id = 1
pokemon_images = {}

def update_status(msg):
    status_label.config(text=msg)
    root.update()

def get_pokemon_data(pid):
    try:
        update_status(f"Loading Pokemon #{pid}...")
        url = f"https://pokeapi.co/api/v2/pokemon/{pid}"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            update_status("Data loaded")
            return response.json()
        else:
            update_status("Error: Pokemon not found")
            return None
    except Exception:
        update_status(f"Error: Connection failed")
        return None

def load_image(url, pid):
    if pid in pokemon_images:
        return pokemon_images[pid]
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            image_data = response.content
            image = Image.open(io.BytesIO(image_data))
            image.thumbnail((250, 250), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            pokemon_images[pid] = photo
            return photo
    except:
        pass
    return None

def display_image(url, pid):
    photo = load_image(url, pid)
    if photo:
        image_label.config(image=photo, text="")
        image_label.image = photo
    else:
        image_label.config(text="No image", image="")

def show_pokemon(data):
    global current_id
    
    if not data:
        return
    
    current_id = data['id']
    prev_btn.config(state=NORMAL if current_id > 1 else DISABLED)
    
    name_label.config(text=data['name'].title())
    id_label.config(text=f"ID: #{data['id']}")
    
    types = [t['type']['name'].title() for t in data['types']]
    type_label.config(text=f"Type: {', '.join(types)}")
    
    stats_text.delete(1.0, END)
    info = f"Height: {data['height']/10}m\n"
    info += f"Weight: {data['weight']/10}kg\n\n"
    info += "Base Stats:\n"
    
    for stat in data['stats']:
        stat_name = stat['stat']['name'].replace('-', ' ').title()
        info += f"  {stat_name}: {stat['base_stat']}\n"
    
    info += "\nAbilities:\n"
    for ability in data['abilities']:
        ability_name = ability['ability']['name'].replace('-', ' ').title()
        info += f"  • {ability_name}\n"
    
    stats_text.insert(1.0, info)
    root.title(f"Pokemon - {data['name'].title()}")
    
    if data['sprites']['front_default']:
        image_label.config(text="Loading image...")
        threading.Thread(target=display_image, 
                        args=(data['sprites']['front_default'], data['id']),
                        daemon=True).start()
    else:
        image_label.config(text="No image", image="")

def load_pokemon(pid):
    data = get_pokemon_data(pid)
    if data:
        show_pokemon(data)

def search_pokemon():
    query = search_entry.get().strip().lower()
    if query:
        load_pokemon(query)
        search_entry.delete(0, END)

def next_pokemon():
    load_pokemon(current_id + 1)

def prev_pokemon():
    if current_id > 1:
        load_pokemon(current_id - 1)

def random_pokemon():
    load_pokemon(random.randint(1, 1025))

title = Label(root, text="Pokemon App", bg='#234567', fg="white", 
             font=("Arial", 24, "bold"))
title.pack(pady=15)

search_frame = Frame(root, bg='#234567')
search_frame.pack(pady=10)

search_label = Label(search_frame, text="Search:", bg='#234567', fg="white",
                    font=("tahoma", 12))
search_label.pack(side=LEFT, padx=5)

search_entry = Entry(search_frame, font=("tahoma", 12), width=20)
search_entry.pack(side=LEFT, padx=5)
search_entry.bind("<Return>", lambda e: search_pokemon())

search_btn = Button(search_frame, text="Search", bg="#001111", fg="yellow",
                   font=("tahoma", 12), command=search_pokemon)
search_btn.pack(side=LEFT, padx=5)

nav_frame = Frame(root, bg='#234567')
nav_frame.pack(pady=10)

prev_btn = Button(nav_frame, text="◀ Previous", bg="#001111", fg="yellow",
                 font=("tahoma", 12), state=DISABLED, command=prev_pokemon)
prev_btn.pack(side=LEFT, padx=10)

random_btn = Button(nav_frame, text="Random", bg="#001111", fg="yellow",
                   font=("tahoma", 12), command=random_pokemon)
random_btn.pack(side=LEFT, padx=10)

next_btn = Button(nav_frame, text="Next ▶", bg="#001111", fg="yellow",
                 font=("tahoma", 12), command=next_pokemon)
next_btn.pack(side=LEFT, padx=10)

image_frame = Frame(root, bg='#001111', relief=SOLID, bd=2)
image_frame.place(x=500, y=320)

image_label = Label(image_frame, text="Loading image...", bg='white',
                   width=250, height=250)
image_label.pack()

info_frame = Frame(root, bg='#234567')
info_frame.pack(pady=10)

name_label = Label(info_frame, text="", bg='#234567', fg="white",
                  font=("tahoma", 20, "bold"))
name_label.pack()

id_label = Label(info_frame, text="", bg='#234567', fg="white",
                font=("tahoma", 14))
id_label.pack()

type_label = Label(info_frame, text="", bg='#234567', fg="white",
                  font=("tahoma", 14))
type_label.pack()

stats_frame = Frame(root, bg='#234567')
stats_frame.place(x=50, y=324, width=350, height=250)

scrollbar = Scrollbar(stats_frame)
scrollbar.pack(side=RIGHT, fill=Y)

stats_text = Text(stats_frame, height=12, width=60, font=("tahoma", 10),
                 bg='white', fg='black', yscrollcommand=scrollbar.set)
stats_text.pack(side=LEFT, fill=BOTH, expand=True)

scrollbar.config(command=stats_text.yview)

status_label = Label(root, text="Ready", bg="#001111", fg="yellow",
                    font=("tahoma", 10), relief=SUNKEN, anchor=W)
status_label.pack(side=BOTTOM, fill=X, pady=(5,0))

load_pokemon(1)

root.mainloop()