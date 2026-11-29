from datetime import date , timedelta
import sqlite3
class ArticleDB:

  connection = None
  cursor = None
  table = None
  def __init__(self, dbname = "articles.db"):
    #connect to db and set connection and create table 
    self.connection = sqlite3.connect(dbname)
    self.cursor = self.connection.cursor()
    self.table = "articles"
    self.cursor.execute("""CREATE TABLE IF NOT EXISTS articles (id INTEGER PRIMARY KEY AUTOINCREMENT,url TEXT UNIQUE, title TEXT, Description TEXT, timestamp TEXT, llm_title TEXT,llm_description TEXT, status INTEGER NOT NULL)""")

  def add_articles(self,newdata:dict):
    #Update new data to table and make the status as 0
    try:
      self.cursor.execute(f"INSERT INTO {self.table} (url,title,description,timestamp,llm_title,llm_description,status) VALUES (?,?,?,?,?,?,?)",(newdata["url"],newdata["title"],newdata["description"],newdata["timestamp"],newdata.get("llm_title",None),newdata.get("llm_description",None),newdata["status"]))
      self.connection.commit()
    except sqlite3.IntegrityError as e:
      print("Error inserting the article: ",e)
  def delete(self,timedelta = timedelta(days = 5)):
    #delete the data according to a timedelta
    pass
  
  def get_data(self,status:int=0):
    self.cursor.execute(f"""SELECT * FROM {self.table} WHERE status = ? """,(status,))
    return self.cursor.fetchall()

  def update_data(self,processed_data:dict)->None:
    #updates the status of the row
    try:
      self.cursor.execute(
        f"""UPDATE {self.table}
          SET llm_title = ?,llm_description=?,status=?
          WHERE id = ?
        """,(processed_data["llm_title"],processed_data["llm_description"],processed_data["status"],processed_data["id"])
      )
      self.connection.commit()
    except Exception as e:
      print("Error updating the processed data : ",e)
  
  def get_all(self)->list[tuple]:
    """Returns all the rows from the table"""
    self.cursor.execute(f"SELECT * FROM {self.table}")
    return self.cursor.fetchall()

  def update_status(self,id:int,status:int)->None:
    self.cursor.execute(f"""
    UPDATE {self.table}
    SET status = ?
    WHERE id = ?
    """,(status,id))
    self.connection.commit()

  def close_db(self)->None:
    """Closes connection of the database"""
    self.connection.close()