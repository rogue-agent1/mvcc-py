#!/usr/bin/env python3
"""MVCC (Multi-Version Concurrency Control) for snapshot isolation."""
import sys

class Version:
    def __init__(self,value,txn_id,deleted=False):
        self.value=value;self.txn_id=txn_id;self.deleted=deleted

class MVCCStore:
    def __init__(self):self.data={};self._txn_counter=0;self._committed=set()
    def begin(self):
        self._txn_counter+=1
        return Transaction(self,self._txn_counter,set(self._committed))
    def _commit(self,txn_id):self._committed.add(txn_id)

class Transaction:
    def __init__(self,store,txn_id,snapshot):
        self.store=store;self.id=txn_id;self.snapshot=snapshot;self.writes={}
    def get(self,key):
        if key in self.writes:
            v=self.writes[key];return None if v.deleted else v.value
        if key in self.store.data:
            for ver in reversed(self.store.data[key]):
                if ver.txn_id in self.snapshot:return None if ver.deleted else ver.value
        return None
    def put(self,key,value):self.writes[key]=Version(value,self.id)
    def delete(self,key):self.writes[key]=Version(None,self.id,True)
    def commit(self):
        for key,ver in self.writes.items():
            self.store.data.setdefault(key,[]).append(ver)
        self.store._commit(self.id)
    def rollback(self):self.writes.clear()

def main():
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        db=MVCCStore()
        t1=db.begin();t1.put("x",10);t1.commit()
        t2=db.begin();t3=db.begin()
        t2.put("x",20)
        assert t3.get("x")==10  # snapshot isolation: sees old value
        t2.commit()
        assert t3.get("x")==10  # still sees snapshot
        t4=db.begin()
        assert t4.get("x")==20  # new txn sees committed value
        # Delete
        t5=db.begin();t5.delete("x");t5.commit()
        t6=db.begin()
        assert t6.get("x") is None
        # Rollback
        t7=db.begin();t7.put("y",99);t7.rollback()
        t8=db.begin()
        assert t8.get("y") is None
        print("All tests passed!")
    else:
        db=MVCCStore();t=db.begin();t.put("key","val");t.commit()
        t2=db.begin();print(f"key = {t2.get('key')}")
if __name__=="__main__":main()
