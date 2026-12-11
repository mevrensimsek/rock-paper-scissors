
import cv2
import mediapipe as mp
import random
import time

kamera = cv2.VideoCapture(0)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

secenekler = ["TAS", "KAGIT", "MAKAS"]

oyuncu_skor = 0
bilgisayar_skor = 0

bilgisayar = "-"
oyuncu = "-"
sonuc_yazi = "SPACE ile basla"

baslangic = None

def hareket_bul(el):
    noktalar = el.landmark
    parmaklar = []

    for uc in [8, 12, 16, 20]:
        if noktalar[uc].y < noktalar[uc - 2].y:
            parmaklar.append(1)
        else:
            parmaklar.append(0)

    if parmaklar == [0, 0, 0, 0]:
        return "TAS"
    elif parmaklar == [1, 1, 1, 1]:
        return "KAGIT"
    elif parmaklar == [1, 1, 0, 0]:
        return "MAKAS"
    else:
        return "Belirsiz"

def kazanan_bul(oyuncu, bilgisayar):
    if oyuncu == bilgisayar:
        return "Berabere"

    elif (
        (oyuncu == "TAS" and bilgisayar == "MAKAS")
        or (oyuncu == "KAGIT" and bilgisayar == "TAS")
        or (oyuncu == "MAKAS" and bilgisayar == "KAGIT")
    ):
        return "Kazandin!"

    else:
        return "Kaybettin!"

while True:
    ret, frame = kamera.read()

    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    sonuc = hands.process(rgb)

    hareket = "Belirsiz"

    if sonuc.multi_hand_landmarks:
        for el in sonuc.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                frame, el, mp_hands.HAND_CONNECTIONS
            )

            hareket = hareket_bul(el)

    if baslangic is not None:
        gecen_sure = time.monotonic() - baslangic

        if gecen_sure < 3:
            sonuc_yazi = str(3 - int(gecen_sure))

        else:
            if hareket in secenekler:
                oyuncu = hareket
                bilgisayar = random.choice(secenekler)

                sonuc_yazi = kazanan_bul(
                    oyuncu, bilgisayar
                )

                if sonuc_yazi == "Kazandin!":
                    oyuncu_skor += 1

                elif sonuc_yazi == "Kaybettin!":
                    bilgisayar_skor += 1

            else:
                sonuc_yazi = "El algilanamadi!"

            baslangic = None

    cv2.putText(frame, "Hareket: " + hareket,
                (20, 35), 0, 0.8, (0, 255, 0), 2)

    cv2.putText(frame, "Sen: " + oyuncu,
                (20, 75), 0, 0.8, (255, 255, 255), 2)

    cv2.putText(frame, "PC: " + bilgisayar,
                (20, 115), 0, 0.8, (255, 255, 255), 2)

    cv2.putText(frame, sonuc_yazi,
                (20, 165), 0, 1.2, (0, 255, 255), 3)

    skor = f"Skor: {oyuncu_skor} - {bilgisayar_skor}"

    cv2.putText(frame, skor,
                (20, 210), 0, 0.9, (255, 255, 255), 2)

    cv2.imshow("Tas Kagit Makas", frame)

    tus = cv2.waitKey(1) & 0xFF

    if tus == ord('q'):
        break

    if tus == 32 and baslangic is None:
        baslangic = time.monotonic()
        oyuncu = "-"
        bilgisayar = "-"

kamera.release()
hands.close()
cv2.destroyAllWindows()
