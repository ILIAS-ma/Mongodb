from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
from datetime import datetime
import uuid
import math

uri = "mongodb+srv://bounabatilias2004_db_user:ilias@iliasexo2.zlkuogj.mongodb.net/?retryWrites=true&w=majority&appName=iliasexo2"

def connect_to_db():
    client = MongoClient(uri, server_api=ServerApi('1'))
    try:
        client.admin.command('ping')
        print("Pinged your deployment. You successfully connected to MongoDB!")
    except Exception as e:
        print(e)
        raise
    return client

class Database:
    def __init__(self, db_name):
        self.client = connect_to_db()
        self.db = self.client[db_name]

    def create_item(self, table, item, created_by=None):
        item['pid'] = str(uuid.uuid4())
        item['created_at'] = datetime.utcnow()
        item['updated_at'] = datetime.utcnow()
        if created_by:
            item['created_by'] = created_by
        return self.db[table].insert_one(item).inserted_id

    def create_items(self, table, items, created_by=None):
        for item in items:
            item['pid'] = str(uuid.uuid4())
            item['created_at'] = datetime.utcnow()
            item['updated_at'] = datetime.utcnow()
            if created_by:
                item['created_by'] = created_by
        return self.db[table].insert_many(items).inserted_ids

    def update_item_by_pid(self, table, pid, item_data, updated_by=None):
        item_data['updated_at'] = datetime.utcnow()
        if updated_by:
            item_data['updated_by'] = updated_by
        return self.db[table].update_one({'pid': pid}, {'$set': item_data})

    def update_items_by_attr(self, table, attributes, items_data, updated_by=None):
        items_data['updated_at'] = datetime.utcnow()
        if updated_by:
            items_data['updated_by'] = updated_by
        return self.db[table].update_many(attributes, {'$set': items_data})

    def get_item_by_pid(self, table, pid, fields=None, pipeline=None):
        match_stage = {'$match': {'pid': pid}}
        project_stage = {'$project': {}}

        if fields is None:
            project_stage['$project'] = {'pid': 1}
        elif len(fields) == 0:
            project_stage['$project'] = {'_id': 0}
        else:
            project_stage['$project'] = {f: 1 for f in fields}
            project_stage['$project']['pid'] = 1

        agg_pipeline = [match_stage, project_stage]
        if pipeline:
            agg_pipeline += pipeline

        result = list(self.db[table].aggregate(agg_pipeline))
        return result[0] if result else None

    def get_item_by_attr(self, table, attributes, fields=None, pipeline=None):
        match_stage = {'$match': attributes}
        project_stage = {'$project': {}}

        if fields is None:
            project_stage['$project'] = {'pid': 1}
        elif len(fields) == 0:
            project_stage['$project'] = {'_id': 0}
        else:
            project_stage['$project'] = {f: 1 for f in fields}
            project_stage['$project']['pid'] = 1

        agg_pipeline = [match_stage, project_stage]
        if pipeline:
            agg_pipeline += pipeline

        return list(self.db[table].aggregate(agg_pipeline))

    def delete_item_by_pid(self, table, pid):
        return self.db[table].delete_one({'pid': pid})

    def delete_items_by_pids(self, table, pids):
        return self.db[table].delete_many({'pid': {'$in': pids}})

    def delete_item_by_attr(self, table, attributes):
        return self.db[table].delete_one(attributes)

    def delete_items_by_attr(self, table, attributes):
        return self.db[table].delete_many(attributes)

    def array_push_item_by_pid(self, table, pid, array_field, new_item, updated_by=None):
        update = {'$push': {array_field: new_item}, '$currentDate': {'updated_at': True}}
        if updated_by:
            update['$set'] = {'updated_by': updated_by}
        return self.db[table].update_one({'pid': pid}, update)

    def array_push_item_by_attr(self, table, attributes, array_field, new_item, updated_by=None):
        update = {'$push': {array_field: new_item}, '$currentDate': {'updated_at': True}}
        if updated_by:
            update['$set'] = {'updated_by': updated_by}
        return self.db[table].update_many(attributes, update)

    def array_pull_item_by_pid(self, table, pid, array_field, item_attr, updated_by=None):
        update = {'$pull': {array_field: item_attr}, '$currentDate': {'updated_at': True}}
        if updated_by:
            update['$set'] = {'updated_by': updated_by}
        return self.db[table].update_one({'pid': pid}, update)

    def array_pull_item_by_attr(self, table, attributes, array_field, item_attr, updated_by=None):
        update = {'$pull': {array_field: item_attr}, '$currentDate': {'updated_at': True}}
        if updated_by:
            update['$set'] = {'updated_by': updated_by}
        return self.db[table].update_many(attributes, update)

    def get_team_with_members(self, team_pid):
        pipeline = [
            {"$match": {"pid": team_pid}},
            {
                "$lookup": {
                    "from": "users",
                    "localField": "member_pids",
                    "foreignField": "pid",
                    "as": "members"
                }
            },
            {"$project": {
                "pid": 1,
                "name": 1,
                "members.pid": 1,
                "members.name": 1,
                "members.email": 1,
                "members.role": 1
            }}
        ]
        result = list(self.db["teams"].aggregate(pipeline))
        return result[0] if result else None

    def get_items(self, table, attributes={}, fields=None, sort=None, skip=0, limit=None, return_stats=False, pipeline=None):
        match_stage = {'$match': attributes}
        project_stage = {'$project': {}}

        if fields is None:
            project_stage['$project'] = {'pid': 1}
        elif len(fields) == 0:
            project_stage['$project'] = {'_id': 0}
        else:
            project_stage['$project'] = {f: 1 for f in fields}
            project_stage['$project']['pid'] = 1

        agg_pipeline = [match_stage, project_stage]

        if sort:
            agg_pipeline.append({'$sort': sort})
        if pipeline:
            agg_pipeline += pipeline
        if skip > 0:
            agg_pipeline.append({'$skip': skip})
        if limit:
            agg_pipeline.append({'$limit': limit})

        results = list(self.db[table].aggregate(agg_pipeline))

        if return_stats:
            count_total = self.db[table].count_documents(attributes)
            pages_count = math.ceil(count_total / limit) if limit else 1
            stats = {
                "itemsCount": len(results),
                "totalItems": count_total,
                "pagesCount": pages_count,
                "firstIndexReturned": skip + 1,
            }
            return results, stats

        return results
if __name__ == "__main__":
    db = Database("sample_mflix")

    # Créer 1 seul user
    pid = db.create_item(
        "users",
        {
            "name": "Ana",
            "email": "ana@example.com",
            "role": "admin"
        },
        created_by="script_test"
    )

    print(f"User created with pid: {pid}")

    # Vérifier que le user a bien été ajouté
    user = db.get_item_by_pid("users", pid, fields=["name", "email", "role", "created_by", "created_at"])
    print("Inserted user:", user)
