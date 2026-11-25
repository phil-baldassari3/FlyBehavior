from ultralytics import YOLO
import os

os.chdir("/Users/philipbaldassari/Desktop/yolo_test")


model = YOLO("/Users/philipbaldassari/Desktop/yolo_test/best.pt")

results = model.predict(source="/Users/philipbaldassari/Desktop/yolo_test/test_video.mov", stream=True, conf=0.05, save=True, device="mps") #device="mps" conf=0.5

def tensor_to_list_of_lists(atensor):
    llist = []
    for row in r.boxes.xyxy:
        rowlist = []
        for i in len(row):
            rowlist.append(float(row[i]))
        llist.append(rowlist)
    return llist

counter = 0

for r in results:
    #print(r)
    #print(r.boxes)
    #print(r.boxes.xyxy)
    #print([[float(x) for x in list(row)] for row in list(r.boxes.xyxy)])
    #print("length: ", len(r.boxes.xyxy))
    #if len(r.boxes.xyxy) != 0:
    print(r.boxes.xyxy)
    print(r.boxes.conf)
    # print(len(r.boxes.xyxy))
    # for i in range(len(r.boxes.xyxy)):
    #     print(r.boxes.xyxy[i], float(r.boxes.conf[i]))
    # for i in r.boxes.xyxy:
    #     for j in i:
    #         print(float(j))
    #     print("############")
    #     print(float(i[0]))
    #     print(float(i[1]))
    #     print(float(i[2]))
    #     print(float(i[3]))
    #     print("################\n")
    #print(r.boxes.data)
    #print(r.boxes.conf)

    counter += 1
    if counter >= 120:
        break

