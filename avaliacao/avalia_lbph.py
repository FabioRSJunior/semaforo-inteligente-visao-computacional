"""Validacao cruzada leave-one-out do classificador LBPH (mesmos parametros do programa final).
Uso: python avaliacao/avalia_lbph.py "Programa final/data"
"""
import sys, os, time, cv2, numpy as np
pasta = sys.argv[1]
X, y, nomes = [], [], sorted(os.listdir(pasta))
for i, d in enumerate(nomes):
    for f in sorted(os.listdir(os.path.join(pasta, d))):
        img = cv2.imread(os.path.join(pasta, d, f), 0)
        X.append(cv2.resize(img, (255, 255))); y.append(i)
y = np.array(y); pred = []
t = time.time()
for k in range(len(X)):
    m = cv2.face.LBPHFaceRecognizer_create()
    idx = [j for j in range(len(X)) if j != k]
    m.train([X[j] for j in idx], y[idx]); pred.append(m.predict(X[k])[0])
pred = np.array(pred)
print("classes:", {n: int((y == i).sum()) for i, n in enumerate(nomes)})
print("acuracia 4 classes: %.1f%% (%d/%d)" % (100*(pred == y).mean(), (pred == y).sum(), len(y)))
prio_real, prio_pred = y <= 1, pred <= 1
tp = (prio_real & prio_pred).sum(); fn = (prio_real & ~prio_pred).sum(); fp = (~prio_real & prio_pred).sum(); tn = (~prio_real & ~prio_pred).sum()
print(f"prioritario (PM/AMB) x comum: VP={tp} FN={fn} FP={fp} VN={tn}")
print("  acerto %.1f%% | recall prioritario %.1f%% | precisao %.1f%%" % (100*(tp+tn)/len(y), 100*tp/(tp+fn), 100*tp/max(tp+fp,1)))
print("confusao (linha=real, coluna=prevista):"); 
for i, n in enumerate(nomes): print(f"  {n:16s}", [int(((y == i) & (pred == j)).sum()) for j in range(len(nomes))])
m = cv2.face.LBPHFaceRecognizer_create(); m.train(X, y); t = time.time()
for x in X[:50]: m.predict(x)
print("tempo por predicao: %.1f ms" % (1000*(time.time()-t)/50))
