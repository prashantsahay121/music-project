# from fastapi import FastAPI

# app = FastAPI()

# users=[]

# @app.get("/")
# def home():
#     return {"message": "API working proper"}

# @app.post("/users")
# def create_user(user:dict):
#     users.append(user)
#     return {"message":"User added","data":user}

# @app.get("/users")
# def get_users():
#     return users


# @app.put("/users/{user_id}")
# def update_user(user_id:int,new_user:dict):
#     if user_id<len(users):
#         users[user_id]=new_user
#         return {"message":"User updated","data":new_user}
#     return {"error":"User not found"}


# @app.delete("/users/{user_id}")
# def delete_user(user_id:int):
#     if user_id < len(users):
#         deleted=users.pop(user_id)
#         return {"message":"User deleted","data":deleted}
#     return {"error":"User not Found"}



from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Artist, Album, Song

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- ARTIST CRUD ----------------

@app.get("/artists")
def get_artists(db: Session = Depends(get_db)):
    artists = db.query(Artist).all()
    return [
        {"id": a.id, "name": a.name, "country": a.country}
        for a in artists
    ]


@app.post("/artists")
def create_artist(name:str, country:str, db:Session=Depends(get_db)):
    artist = Artist(name=name, country=country)
    db.add(artist)
    db.commit()
    db.refresh(artist)
    return artist

@app.put("/artists/{id}")
def update_artist(id:int, name:str, country:str, db:Session=Depends(get_db)):
    artist = db.query(Artist).filter(Artist.id==id).first()
    artist.name = name
    artist.country = country
    db.commit()
    return {"message":"success"}

@app.delete("/artists/{id}")
def delete_artist(id:int, db:Session=Depends(get_db)):
    artist = db.query(Artist).filter(Artist.id==id).first()
    db.delete(artist)
    db.commit()
    return {"message":"Deleted"}

# ---------------- ALBUM CRUD ----------------

@app.get("/albums")
def get_albums(db: Session = Depends(get_db)):
    albums = db.query(Album).all()
    return [
        {"id": a.id, "title": a.title, "release_year": a.release_year}
        for a in albums
    ]


@app.post("/albums")
def create_album(title:str, year:int, artist_id:int, db:Session=Depends(get_db)):
    album = Album(title=title, release_year=year, artist_id=artist_id)
    db.add(album)
    db.commit()
    return album

# ---------------- SONG CRUD ----------------

@app.get("/songs")
def get_songs(db: Session = Depends(get_db)):
    songs = db.query(Song).all()
    return [
        {"id": s.id, "title": s.title, "duration": s.duration}
        for s in songs
    ]


@app.post("/songs")
def create_song(title:str, duration:int, album_id:int, db:Session=Depends(get_db)):
    song = Song(title=title, duration=duration, album_id=album_id)
    db.add(song)
    db.commit()
    return song


#==============================================================================
#Artist with Albums API

@app.get("/artists-with-albums")
def artists_with_albums(db:Session=Depends(get_db)):
    artists = db.query(Artist).all()
    result=[]

    for a in artists:
        result.append({
            "id":a.id,
            "name":a.name,
            "country":a.country,
            "albums":[
                {"id":al.id,"title":al.title,"year":al.release_year}
                for al in a.albums
            ]
        })
    return result


#album with Songs API

@app.get("/albums-with-songs")
def albums_with_songs(db:Session=Depends(get_db)):
    albums=db.query(Album).all()
    data=[]

    for a in albums:
        data.append({
            "id":a.id,
            "title":a.title,
            "songs":[
                {"id":s.id,"title":s.title,"duration":s.duration}
                for s in a.songs
            ]
        })
    return data

#JOIN Query Example

@app.get("/songs-with-album-artist")
def song_album_artist(db:Session=Depends(get_db)):
    data=db.query(Song,Album,Artist)\
        .join(Album,Song.album_id==Album.id)\
        .join(Artist,Album.artist_id==Artist.id).all()

    result=[]
    for s,a,ar in data:
        result.append({
            "song":s.title,
            "album":a.title,
            "artist":ar.name
        })
    return result


#Search API (by name)

@app.get("/artists/search")
def search_artist(name:str, db:Session=Depends(get_db)):
    return db.query(Artist)\
        .filter(Artist.name.ilike(f"%{name}%")).all()


#Filter API (country)
@app.get("/artists/filter")
def filter_artist(country:str, db:Session=Depends(get_db)):
    return db.query(Artist).filter(Artist.country==country).all()


#Pagination API
@app.get("/artists/paged")
def paged_artists(page:int=1, limit:int=10, db:Session=Depends(get_db)):
    offset=(page-1)*limit
    return db.query(Artist).offset(offset).limit(limit).all()


#Songs filter
@app.get("/songs/filter")
def filter_songs(duration:int, db:Session=Depends(get_db)):
    return db.query(Song).filter(Song.duration>=duration).all()


#Combined filter
@app.get("/albums/search")
def search_album(title:str, year:int, db:Session=Depends(get_db)):
    return db.query(Album)\
        .filter(Album.title.ilike(f"%{title}%"), Album.release_year>=year)\
        .all()



from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
