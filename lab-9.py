# =========================================================================
# Lab 9 : Programmation avancée & Administration MySQL avec Python
# =========================================================================
import datetime
import subprocess
import click
import mysql.connector
from mysql.connector import pooling
from sqlalchemy import Column, Date, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# -------------------------------------------------------------------------
# 1. Connexion avec Pooling (mysql-connector-python)
# -------------------------------------------------------------------------
pool = pooling.MySQLConnectionPool(
    pool_name="app_pool",
    pool_size=5,
    host="localhost",
    user="root",
    password="VotreMdp",
    database="universite",
    autocommit=False,
)


def get_conn():
  return pool.get_connection()


# -------------------------------------------------------------------------
# 2. ORM SQLAlchemy pour CRUD
# -------------------------------------------------------------------------
engine = create_engine("mysql+pymysql://root:VotreMdp@localhost/universite")
Session = sessionmaker(bind=engine)
Base = declarative_base()


class Etudiant(Base):
  __tablename__ = "ETUDIANT"
  id = Column(Integer, primary_key=True)
  nom = Column(String(100), nullable=False)
  email = Column(String(150), nullable=False, unique=True)
  # inscriptions = relationship("Inscription", back_populates="etudiant")


def init_db():
  Base.metadata.create_all(engine)
  print("Tables créées via SQLAlchemy.")


# -------------------------------------------------------------------------
# 3. Automatisation du backup via Python (mysqldump)
# -------------------------------------------------------------------------
def run_backup():
  ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
  filename = f"dump_universite_{ts}.sql"
  subprocess.run([
      "mysqldump",
      "-u",
      "root",
      "-pVotreMdp",
      "--routines",
      "--triggers",
      "universite",
      "-r",
      filename,
  ])
  print("Backup saved to", filename)


# -------------------------------------------------------------------------
# 4. CLI Python avec Click
# -------------------------------------------------------------------------
@click.group()
def cli():
  pass


@cli.command()
@click.argument("titre")
def add_course(titre):
  conn = get_conn()
  cur = conn.cursor()
  cur.execute(
      "INSERT INTO COURS (titre, credits) VALUES (%s, %s)", (titre, 3)
  )
  conn.commit()
  click.echo(f"Cours '{titre}' ajouté.")
  conn.close()


@cli.command()
def backup():
  run_backup()


if __name__ == "__main__":
  cli()
