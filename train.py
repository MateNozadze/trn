import matplotlib.pyplot as plt
import pandas as pd
import sqlite3 as sql
import os
class Student:
    def __init__(self, student_id, name, subjects):
        self.student_id = student_id
        self.name = name
        self.subjects = subjects
    
    def display_info(self):
        print(f"ID: {self.student_id}, Name: {self.name}")
        for i, subject in enumerate(self.subjects, start=1):
            print(f"Subject {i}: {subject}")
    
    @staticmethod
    def create_table(conn):
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY,
                name TEXT,
                subject1 TEXT,
                subject2 TEXT,
                subject3 TEXT,
                subject4 TEXT,
                subject5 TEXT,
                subject6 TEXT,
                subject7 TEXT
            )
        ''')
        conn.commit()
    def save_to_db(self, conn):
        cursor= conn.cursor()
        cursor.execute('''
            INSERT INTO students (id, name, subject1, subject2, subject3, subject4, subject5, subject6, subject7)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (self.student_id, self.name, *self.subjects))
        conn.commit()
    @staticmethod
    def add_gpa_column(conn):
        cursor = conn.cursor()
        try:
            cursor.execute('ALTER TABLE students ADD COLUMN gpa REAL')
        except sql.OperationalError:
            pass
        conn.commit()
    
    def calculate_gpa(self):

        positive_scoers= [s for s in self.subjects if s>=50]
        return sum(positive_scoers)*0.025
    

    def update_gpa(self,conn):
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE students
            SET gpa = ?
            WHERE id = ?
        ''', (self.calculate_gpa(), self.student_id))
        conn.commit()
    
    @staticmethod
    def check_scores(student):
        return all(s >= 50 for s in student.subjects)
    
    @staticmethod
    def plot_gpa_distribution(students):
        
        passed_students = [s for s in students if Student.check_scores(s)]

        top10=passed_students[:10] 
        names = [student.name for student in top10]
        gpas = [student.calculate_gpa() for student in top10]

        plt.bar(names, gpas)
        plt.xlabel('Students')
        plt.ylabel('GPA')
        plt.title('GPA Distribution of Top 10 Students')
        plt.show()

    #4
    @staticmethod
    def filter_students_by_gpa(students, predicate):
        return [s for s in students if predicate(s)]


if __name__ == "__main__":
    
    df= pd.read_excel('task_data.xlsx')
    students = []
    for index, row in df.iterrows():
        student_id = row['id']
        name = row['name']
        subjects = [row[f"subject{i}"] for i in range(1, 8)] 
        student = Student(student_id, name, subjects)
        students.append(student)
        
    for student in students:
        student.display_info()

    if os.path.exists('students.db'):
        os.remove('students.db')
    conn = sql.connect('students.db')

    Student.create_table(conn)
    
    for student in students:
        student.save_to_db(conn)

    Student.add_gpa_column(conn)
    for student in students:
        student.update_gpa(conn)
    
    Student.plot_gpa_distribution(students)

    top_students = Student.filter_students_by_gpa(students, lambda s: s.calculate_gpa() >= 3.5)

    print("\nTop Students (GPA >= 3.5):")
    for student in top_students:
        print(f"{student.name} - GPA: {student.calculate_gpa()}")
