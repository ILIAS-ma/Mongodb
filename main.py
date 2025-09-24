from pymongo import MongoClient
from datetime import datetime

uri = "mongodb+srv://bounabatilias2004_db_user:ilias@iliasexo2.zlkuogj.mongodb.net/?retryWrites=true&w=majority&appName=iliasexo2"
client = MongoClient(uri)
db = client["sample_mflix"]

def exo1():
    print("[Exo 1] Films sortis en 1999 :")
    pipeline = [{"$match": {"year": 1999}}, {"$project": {"title": 1, "_id": 0}}, {"$limit": 5}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo2():
    print("[Exo 2] Films dont le genre inclut 'Comedy' :")
    pipeline = [{"$match": {"genres": "Comedy"}}, {"$project": {"title": 1, "_id": 0}}, {"$limit": 5}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo3():
    print("[Exo 3] Film avec le titre exact 'The Matrix' :")
    pipeline = [{"$match": {"title": "The Matrix"}}, {"$project": {"title": 1, "_id": 0}}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo4():
    print("[Exo 4] Films avec runtime > 120 :")
    pipeline = [{"$match": {"runtime": {"$gt": 120}}}, {"$project": {"title": 1, "_id": 0}}, {"$limit": 5}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo5():
    print("[Exo 5] Tous les films (title + year) :")
    pipeline = [{"$project": {"title": 1, "year": 1, "_id": 0}}, {"$limit": 5}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"], "(", m["year"], ")")

def exo6():
    print("[Exo 6] Films avec imdb.rating > 8 :")
    pipeline = [{"$match": {"imdb.rating": {"$gt": 8}}}, {"$project": {"title": 1, "_id": 0}}, {"$limit": 5}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo7():
    print("[Exo 7] Films sortis entre 1990 et 2000 :")
    pipeline = [{"$match": {"year": {"$gte": 1990, "$lte": 2000}}}, {"$project": {"title": 1, "_id": 0}}, {"$limit": 5}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo8():
    print("[Exo 8] Films avec genres 'Action' ET 'Sci-Fi' :")
    pipeline = [{"$match": {"genres": {"$all": ["Action", "Sci-Fi"]}}}, {"$project": {"title": 1, "_id": 0}}, {"$limit": 5}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo9():
    print("[Exo 9] Films avec 'Tom Hanks' au casting :")
    pipeline = [{"$match": {"cast": "Tom Hanks"}}, {"$project": {"title": 1, "_id": 0}}, {"$limit": 5}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo10():
    print("[Exo 10] Films dont le plot contient 'space', top 10 IMDb :")
    pipeline = [{"$match": {"plot": {"$regex": "space", "$options": "i"}}}, {"$sort": {"imdb.rating": -1}}, {"$limit": 10}, {"$project": {"title": 1, "_id": 0}}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"])

def exo11():
    print("[Exo 11] 5 films les plus récents :")
    pipeline = [{"$sort": {"year": -1}}, {"$limit": 5}, {"$project": {"title": 1, "year": 1, "_id": 0}}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"], "(", m["year"], ")")

def exo12():
    print("[Exo 12] Comédies avec le plus long runtime :")
    pipeline = [{"$match": {"genres": "Comedy"}}, {"$sort": {"runtime": -1}}, {"$limit": 5}, {"$project": {"title": 1, "runtime": 1, "_id": 0}}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"], "| Runtime:", m["runtime"])

def exo13():
    print("[Exo 13] Nombre total de films par genre :")
    pipeline = [{"$unwind": "$genres"}, {"$group": {"_id": "$genres", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}]
    for r in db.movies.aggregate(pipeline):
        print(" -", r["_id"], ":", r["count"])

def exo14():
    print("[Exo 14] Note moyenne IMDb par genre :")
    pipeline = [{"$unwind": "$genres"}, {"$group": {"_id": "$genres", "avg_rating": {"$avg": "$imdb.rating"}}}, {"$sort": {"avg_rating": -1}}]
    for r in db.movies.aggregate(pipeline):
        print(" -", r["_id"], ":", round(r["avg_rating"], 2) if r["avg_rating"] else "N/A")

def exo15():
    print("[Exo 15] Acteurs les plus fréquents :")
    pipeline = [{"$unwind": "$cast"}, {"$group": {"_id": "$cast", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}, {"$limit": 5}]
    for r in db.movies.aggregate(pipeline):
        print(" -", r["_id"], ":", r["count"])

def exo16():
    print("[Exo 16] Nombre de commentaires par film :")
    pipeline = [{"$group": {"_id": "$movie_id", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}, {"$limit": 5}]
    for r in db.comments.aggregate(pipeline):
        print(" - Movie ID", r["_id"], ":", r["count"], "commentaires")

def exo17():
    print("[Exo 17] Film avec le plus grand nombre de votes IMDb :")
    pipeline = [{"$sort": {"imdb.votes": -1}}, {"$limit": 1}, {"$project": {"title": 1, "year": 1, "votes": "$imdb.votes", "_id": 0}}]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"], "(", m["year"], ") | Votes:", m["votes"])

def exo18():
    print("[Exo 18] Films avec leurs commentaires (limités) :")
    pipeline = [
        {"$lookup": {"from": "comments", "localField": "_id", "foreignField": "movie_id", "as": "comments"}},
        {"$project": {"title": 1, "year": 1, "comments": {"$slice": ["$comments", 3]}}},
        {"$limit": 5}
    ]
    for m in db.movies.aggregate(pipeline):
        print(" -", m["title"], "(", m["year"], "):", [c.get("text") for c in m["comments"]])

def exo19():
    print("[Exo 19] Films avec au moins un commentaire après 2020 :")
    pipeline = [
        {"$lookup": {"from": "comments", "localField": "_id", "foreignField": "movie_id", "as": "comments"}},
        {"$set": {"comments": {"$filter": {"input": "$comments", "as": "c", "cond": {"$gt": ["$$c.date", datetime(2020, 1, 1)]}}}}},
        {"$project": {"title": 1, "year": 1, "comments": {"$slice": ["$comments", 3]}}},
        {"$limit": 5}
    ]
    for m in db.movies.aggregate(pipeline):
        if m["comments"]:
            print(" -", m["title"], "(", m["year"], "):", [c.get("text") for c in m["comments"]])

def exo20():
    print("[Exo 20] Lister les utilisateurs avec leurs films favoris :")
    pipeline = [
        {"$lookup": {"from": "movies", "localField": "favorites", "foreignField": "_id", "as": "favorite_movies"}},
        {"$project": {"name": 1, "favorite_movies.title": 1}},
        {"$limit": 5}
    ]
    for u in db.users.aggregate(pipeline):
        print(" -", u["name"], ":", [m.get("title") for m in u.get("favorite_movies", [])])

def exo21():
    print("[Exo 21] Nombre de commentaires par utilisateur :")
    pipeline = [{"$group": {"_id": "$email", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}, {"$limit": 5}]
    for r in db.comments.aggregate(pipeline):
        print(" -", r["_id"], ":", r["count"], "commentaires")

def main():
    exo1()
    exo2()
    exo3()
    exo4()
    exo5()
    exo6()
    exo7()
    exo8()
    exo9()
    exo10()
    exo11()
    exo12()
    exo13()
    exo14()
    exo15()
    exo16()
    exo17()
    exo18()
    exo19()
    exo20()
    exo21()

if __name__ == "__main__":
    main()
