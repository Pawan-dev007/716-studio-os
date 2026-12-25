import sys; from foley import *
B=5.25; A=62/24; m=Mix(B+A); v=voice(sys.argv[1],9.5,16.0); m.wind(0,B+A); shovel(m,0,B); shovel(m,B,A,False); m.add(v,.63,1); m.save(sys.argv[2])
