import mysql.connector

class Enrollment_db:
    def __init__(self):
        try:
            self.con=mysql.connector.connect(user="root",password="rootroot",host="localhost",database="course_enrollment")
            print("Database connected successfully")
        except mysql.connector.Error as e:
            self.con=None
            print("Connection failed:", e)

    # 1.Enroll Student
    def create(self,name,course,duration,date,fee,status):
        try:
            if duration<=0:
                print("Duration must be positive")
                return
            if fee<0:
                print("Fee cannot be negative")
                return
            cursor=self.con.cursor()
            query="""insert into enrollments(student_name,course_name,duration_months,enrollment_date,fee,status)
                  values(%s,%s,%s,%s,%s,%s)"""
            data=(name, course, duration, date, fee, status)
            cursor.execute(query, data)
            self.con.commit()
            print("Student enrolled successfully")
            cursor.close()
        except mysql.connector.Error as e:
            print("Failed to enroll:", e)

    # 2.View all Enrollments
    def read(self, status, choice):
        try:
            cursor=self.con.cursor()
            if choice==1:
                order="enrollment_date DESC"
            else:
                order="fee DESC"
            if status=="":
                query="select * from enrollments order by " + order
                cursor.execute(query)
            else:
                query="select * from enrollments where status=%s order by " + order
                cursor.execute(query,(status,))
            records=cursor.fetchall()
            if records:
                for row in records:
                    print(row)
            else:
                print("No Records Found")
            cursor.close()
        except mysql.connector.Error as e:
            print("Failed to read:",e)

    # 3.Search Enrollment
    def retrieve(self, choice, value1, value2):
        try:
            cursor=self.con.cursor()
            if choice==1:
                query="select * from enrollments where enrollment_id=%s"
                data=(value1,)
            else:
                query="""select * from enrollments where student_name like %s or course_name like %s"""
                data=("%" + value1 + "%", "%" + value2 + "%")
            cursor.execute(query, data)
            records = cursor.fetchall()
            if records:
                for row in records:
                    print(row)
            else:
                print("No Records Found")
            cursor.close()
        except mysql.connector.Error as e:
            print("Failed to search:",e)

    # 4.Update Status and Fee
    def update(self,id,status,fee):
        try:
            cursor=self.con.cursor()
            if fee=="":
                query="update enrollments set status=%s where enrollment_id=%s"
                data=(status,id)
            else:
                if float(fee)<0:
                    print("Fee cannot be negative")
                    return
                query="""update enrollments set status=%s, fee=%s where enrollment_id=%s"""
                data=(status,float(fee),id)
            cursor.execute(query,data)
            self.con.commit()
            if cursor.rowcount>0:
                print("Updated successfully")
                print("Records updated:",cursor.rowcount)
            else:
                print("No Record Found")
            cursor.close()
        except mysql.connector.Error as e:
            print("Failed to update:",e)

    # 5.Delete Enrollment
    def delete(self,id):
        try:
            cursor=self.con.cursor()
            query="delete from enrollments where enrollment_id=%s"
            data=(id,)
            cursor.execute(query, data)
            if cursor.rowcount > 0:
                self.con.commit()
                print("Enrollment deleted successfully")
            else:
                print("No Record Found")
            cursor.close()
        except mysql.connector.Error as e:
            print("Failed to delete:", e)

    # 6.Enrollment Summary
    def summary(self):
        try:
            cursor=self.con.cursor()
            query="""select count(*),sum(fee),avg(fee) from enrollments"""
            cursor.execute(query)
            record=cursor.fetchone()
            print("Total Enrollments:",record[0])
            print("Total Fees:",record[1] or 0)
            print("Average Fee:",record[2] or 0)
            query="""select status, count(*) from enrollments group by status"""
            cursor.execute(query)
            records=cursor.fetchall()
            print("Enrollment Count By Status:")
            for row in records:
                print(row)
            cursor.close()
        except mysql.connector.Error as e:
            print("Failed to generate summary:",e)


# Menu-Driven
b=Enrollment_db()
if b.con:
    while(1):
        print("\nCOURSE ENROLLMENT MANAGEMENT SYSTEM")
        print("1. Enroll Student")
        print("2. View All Enrollments")
        print("3. Search Enrollment")
        print("4. Update Enrollment Status")
        print("5. Delete Enrollment")
        print("6. Enrollment Summary")
        print("7. Exit")

        ch=int(input("Enter your choice:"))
        if ch==1:
            n=input("Enter student name:")
            c=input("Enter course name:")
            d=int(input("Enter duration in months:"))
            date=input("Enter enrollment date (YYYY-MM-DD):")
            f=float(input("Enter fee:"))
            s=input("Enter status (Active/Completed/Cancelled):")
            if s not in ["Active", "Completed", "Cancelled"]:
                print("Invalid status")
            else:
                b.create(n,c,d,date,f,s)
        elif ch==2:
            s=input("Enter status or press Enter for all:")
            print("1. Sort by enrollment date")
            print("2. Sort by highest fee")
            choice=int(input("Enter choice:"))
            if choice not in [1,2]:
                print("Invalid choice")
            else:
                b.read(s, choice)
        elif ch==3:
            print("1. Search by Enrollment ID")
            print("2. Search by Student Name or Course Name")
            choice = int(input("Enter choice:"))
            if choice==1:
                i=int(input("Enter enrollment ID:"))
                b.retrieve(1,i,"")
            elif choice==2:
                n=input("Enter student name (or blank):")
                c=input("Enter course name (or blank):")
                if n=="" and c=="":
                    print("Enter at least one search value")
                else:
                    b.retrieve(2,n,c)
            else:
                print("Invalid choice")
        elif ch == 4:
            i=int(input("Enter enrollment ID:"))
            s=input("Enter new status (Active/Completed/Cancelled):")
            if s not in ["Active","Completed","Cancelled"]:
                print("Invalid status")
            else:
                f=input("Enter new fee or press Enter to skip:")
                b.update(i,s,f)
        elif ch==5:
            i=int(input("Enter enrollment ID:"))
            confirm=input("Are you sure you want to delete? (yes/no):")
            if confirm.lower()=="yes":
                b.delete(i)
            else:
                print("Deletion cancelled")
        elif ch==6:
            b.summary()
        elif ch==7:
            print("Thank you")
            b.con.close()
            exit()
        else:
            print("Invalid Input")
else:
    print("Program stopped because database connection failed")

# Inside Workbench
# ----------------
# -- CREATE DATABASE course_enrollment;
# use course_enrollment;
#
# -- CREATE TABLE enrollments(
# --     enrollment_id INT PRIMARY KEY AUTO_INCREMENT,
# --     student_name VARCHAR(100),
# --     course_name VARCHAR(100),
# --     duration_months INT CHECK(duration_months>0),
# --     enrollment_date DATE,
# --     fee DECIMAL(10,2) CHECK(fee>=0),
# --     status VARCHAR(20));
#
# SELECT * FROM enrollments;