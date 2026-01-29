from datetime import datetime,timedelta

class Train:

    def __init__(self,number,name,train_type,zone,source,destination,days,arrival_time,departure_time=None,stops=True,passing_duration=None):
        self.number=number
        self.name=name
        self.train_type=train_type
        self.zone=zone
        self.source=source
        self.destination=destination
        self.days=days
        self.arrival_time=arrival_time
        self.stops=stops
        self.platform=None

        if not stops:
            if passing_duration is None:
                raise ValueError("Passing train must have passing duration")
            self.departure_time=arrival_time+timedelta(minutes=passing_duration)
        else:
            self.departure_time=departure_time
        if self.departure_time is None:
            raise ValueError("Departure time must be provided (or autocalculated)")

#platform class to manage and maintain the platform effeciently and make sure only one train can be assigned in a paticular platform at a paticular time slot weather passing or halting to ensure no collison in stations

class Platform:
    def __init__(self,platform_no):
    #to store all the trains assigned to this platform
        self.trains=[]
        self.platform_no=platform_no
#check for platform avaibaility
    def is_available(self,train):
        for t in self.trains:

            # this is to check the overlapping of the train timings
            #if the  train is already in the list
            if t is train:
                continue
            #checks for valid departure and arival
            if not (train.arrival_time and train.departure_time):
                continue
            #check if it has arrival and departure both 
            if not (t.arrival_time and t.departure_time):
                continue
            #checking  for overlapping time

            if (train.arrival_time < t.departure_time) and (t.arrival_time <train.departure_time):
                return False
        return True
    def assign_train(self, train):
        if train not in self.trains:
           self.trains.append(train)
        train.platform=self.platform_no
    def remove_train(self,train):
        if train in self.trains:
            self.trains.remove(train)
        train.platform=None
        

#station class to manage all the platforms of a paticular station and manage the trains in the platforms
class Station:
    def __init__(self,name,platform_count):
        self.name=name
        self.platforms={i:Platform(i) for i in range(1,platform_count+1)}
#for assigning all the trains of the station in a list 
        self.all_trains=[]

    def add_train(self,train):
        self.all_trains.append(train)

    def assign_platform(self,train,platform_no):
            if platform_no not in self.platforms:
                print("invalid platform number")
                return False
            platform=self.platforms[platform_no]

            if not platform.is_available(train):
                print(f"overlapping detected : platform {platform_no} is already occupied.")
                return False
            if train.platform is not None:
                self.platforms[train.platform].remove_train(train)
            
            platform.assign_train(train)
            print(f"Train {train.number} assigned to platform {platform_no}.")
            return True
    def reschedule_train(self,train,new_arrival,new_departure=None,passing_duration=None):
            old_arr=train.arrival_time
            old_dep=train.departure_time

            train.arrival_time=new_arrival

            if not train.stops:
                if passing_duration is None :
                    raise ValueError("passing train must have passing_duration")
                train.departure_time=new_arrival+timedelta(minutes=passing_duration)
            else:
                train.departure_time=new_departure


            if train.platform is not None:
                if not self.platforms[train.platform].is_available(train):
                    train.arrival_time=old_arr
                    train.departure_time=old_dep
                    print("cannot reschedule ::->overlaping time ")
                    return False
            print(f"train {train.number} rescheduled successfully.")
            return True
    def upcoming_one_hour_dash_board(self):
        now=datetime.now()
        one_hour= now + timedelta(hours=1)
        #extracting day from the whole time details
        today=now.strftime("%a")
        print("upcomming trains in next 1 hour")
#list for upcoming trains
        upcoming=[]
        for train in self.all_trains:
            if today not in train.days:
                continue
            if not (train.arrival_time and train.departure_time):
                continue
            if now<=train.arrival_time <=one_hour:
                upcoming.append(train)
        #sorting trains by arrivals
        upcoming.sort(key=lambda t:t.arrival_time)

        if not upcoming :
            print("no trains scheduled for the next 1 hour")
            return

        header= f"{'No':<6}{'Name':<25}{'Type':<12}{'PF':<12}{'From':<15}{'To':<15}{'Arr':<6}{'Dep':<6}"
        print(header)
        print("-"*len(header))
        for tr in upcoming:
            num = str(tr.number)
            nm = tr.name[:25]
            tp = tr.train_type
            pf = tr.platform if tr.platform is not None else "-"
            src = tr.source[:15]
            dst = tr.destination[:15]
            arr = tr.arrival_time.strftime("%H:%M")
            dep = tr.departure_time.strftime("%H:%M")

            print(f"{num:<6} {nm:<25} {tp:<12} {pf:<4} {src:<15} {dst:<15} {arr:<6} {dep:<6}")

def input_time(promt):
    while True:
            try:
                t=input(promt+"(HH:MM):").strip()
                parsed=datetime.strptime(t,"%h:%m")
                today=datetime.now()
                return datetime(today.year,today.month,today.day,parsed.hour,parsed.minute)
            except ValueError:
                print("invalid time use HH:MM (24-hour format).")

def input_int(prompt,minv=None,maxv=None):
            while True:
                try:

                    v=int (input(prompt))
                    if minv is not None and v<minv:
                        print(f"must be >={minv}")
                        continue
                    if maxv is not None and v>maxv:
                        print (f"must be<={maxv}")
                        continue
                    return v
                except ValueError:
                    print("enter a valid integer")
        
def add_train_ui(station):
    number=int(input("Train number"))
    name=input("train name")
    train_type=input("train type:").strip()
    zone=input("Zone").strip()
    source=input("source Station:").strip()
    destination=input("destination Station:").strip()

    days_in=input("Running Days(mon,tue,wed,thu,fri,sat,sun):").strip()
    days=[d.strip().capitalize()[:3] for d in days_in.split(",") if d.strip()]

    stops_in=input("does the train stop at this station(yes/no):")
    stops=stops_in=="yes"

    arrival=input_time("arrival time")
    if stops:
        departure = input_time("Departure Time")
        train = Train(number, name, train_type, zone, source, destination,days, arrival, departure, stops=True)
    else:
        pd = input_int("Passing duration (min): ", 1)
        train = Train(number, name, train_type, zone, source, destination,days, arrival, stops=False, passing_duration=pd)

    station.add_train(train)
    print("Train added successfully!")


def assign_platform_ui(station):
    num=int (input("enter the train number"))
    train=next((t for t in station.all_trains if t.number==num),None)
    if  not train:
        print("train not found")
        return
    pf=int(input("platform number:",1,len(station.platforms)))
    station.assign_platform(train,pf)

    
def reschedule_train_ui(station):
    num=int(input("train number:"))
    train=next((t for t in station.all_trains if t.number==num),None)
    if not train:
        print("train not found")
        return
    new_arr=input_time("new arrival time")
    if train.stops:
            new_dep=input_time("new departure time")
            station.reschedule(train,new_Arr,new,dep)
    else:
        pd=int(input("new passing duration(min):",1))
        station.reschedule_train(train,new_arr,passing_duration=pd)     

def menuforchoices():

    print("Station Train management System")
    print("1. add train")
    print("2. Assign/reassign platform")
    print("3. reschedule train")
    print("4. Show upcomming tains 1 Hour Band")
    print("5. Exit")

def main():

    s_name=input("enter the name of the station").strip()
    p_count=int(input("enter the number of platforms:"))
    station=Station(s_name,p_count)

    while True:
       menuforchoices()
       if choice==1:
           add_train_ui(station)
       elif choice ==2:
            assign_platform_ui(station)
       elif choice==3:
            reschedule_train_ui(station)
       elif choice==4:
            station.upcoming_one_hour_board()
       elif choice==5:
            print("Thankyou for using")
            break
       else:
            print("invalid choice...enter a valid choice from the list")


if __name__=="__main__":
    main()



    
    
