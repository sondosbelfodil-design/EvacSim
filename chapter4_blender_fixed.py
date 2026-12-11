"""Blender visualizer for the Chapter 4 schematic decision-theory ABM.
Open in Blender Scripting and Run Script. The matching JSON must be alongside
this script (or set JSON_PATH below). This replaces objects only in its own
ABM collection. Flames are decorative, not a physical or hazard model.
"""
import bpy, json, math
from pathlib import Path
from mathutils import Vector

_EXAMPLE_DATA = (
    'eNrtnUuPIzmSoP9LnjMF2oNmZN9mgL0t9rTAHhqNRk5VTHcCVZWNrOyaGQzmv6+ZS66QRCM9XKmoSikcfahO95DkdJIf7W3//e7X'
    'H/7+9PPHd39698PfP/7j69MX/rC/8vXTDx9+g3fv3/349d2f4P27Xz7/+PTruz/997v/nf76948//ZTe/enPH+r79D795b1f+5fD'
    'hQ8yX/nXw5XjBf8Y2LV08qn9v08+tL9w9hm0S6e/tP/3yWf2Fw7/hvPH4/21k8c7XHl+PH7+2Px486eOjzd/aH68k8/Mjzd/5vh4'
    '82fmx/N//98vH3/59d+fvqTpe2h65PkaHK753/2/p1+/+vNBPgz8f32cLhz//X8+f/n69+kD4Bf+5/27px//5jP05z8fpuP981T9'
    '5f2fDzPSXvwXeHcyO/NfRhf3H2uv24hP5mr+huji/mOX1+HwtHD6YHB42ouL+6eF0weAw9NeXDw+7cX1/dPC+QP8a3Tx+LQQj+J5'
    'Lv3G879OZ/T0TvOU0yRfzMg0zxdvaD/X8/74i83+039++upzPX/F4VP7P7T7X55+/edPX327/vr1y8evT3/7L9vhP3/6z6cf7a9+'
    'fbL//CnZt/z28Yd/2l37V07+oZ8/fvrl0y9/m27+/PTxl79+/fTz07s/ke4Kv3/39fPXjz8dLgEaE374/PM/fnr6av/8+uWfT/un'
    '+ut+5ZbDv/bLdv7XYdES23L9+LenX6Yx/Pe7T/vH+fXrxy/2x8f5+LePvz799dd/TE8LO6pck9QiWEqlal95uJV2Kgq1FEbOpYLa'
    's3/+t08/ffrqg/7y9OM/f5iG/eXp4w9fP33+Zfqtf3v6+8ffPn3+Yn/x8bfPn/y+Df3rJxvgj5/sQX75wcedd/an9lR/e/Lnmqfh'
    '3+0vf7VhsEzP7OM/eZXvB6/8f97vBwtLg2VELKhUUTJU1ONgo1sno/3l85efP/50Nlg5G+wvTx+/7JfM6uESXDtcPBvutIXPhwtS'
    'tIAyFgFipJPhtrfGw8Wz4f77559++vwf4WhRhqPFfO1o6WS0BziejxYpqSRilcxk//9ktO2t8WjpfCX/aEf4p9+ewvECno33QIx5'
    'uEDXDpfP13I7ubZciUoSKrXWDCf7VjTnkitlYK7q62th49YbTS6Xa0eblyY3QSIEJMpIkOF0Kbe3xpObX7xzF+ZWrx2tnG/cAMqZ'
    'syBlAnUynwy2uTMeK798IV9g6nACHinF1w5WlyhFkFKtiQBrsqPmbLTNrfFwy60odfVCLuejTe22ZeduSsKsJJRP9i0pE2dIUI3I'
    'yU7ls+H+9vTlv/76635AzyOGm83wJHpcN+h6tnubczftTMawM0YrVl+25XTQ7a01aP6G3Xu9lLEoUyVBQVTNIpByllNYNbfGw9Vb'
    'iRmcrh4vnMO53cEMZGs2q61rlyZOparLO2tGO9i/MN6/UK8eLI7Z7AuWTUwGEps9O4LxbC1f3rrVWl6a3Ku3LtB479oUpkRJJBfK'
    'VerJyZtMZjY8Q62ak9ak/AJe3Wr7El49Yj4fcYtoKJrZKOzHLCGeruf21niG4drhNnC+ergLopWvWptGzMVwZOdS4pMJzlDsOGLb'
    'wiZn5oSLkuSL1YSL4V4u6Hz9gpbz8QYncNZSU82GJVbEfKonNLcWphdfqPKOZxevn11dUhNSAlN6VAxKhcuZVtTeWqPy9gd7IVxd'
    '7tyrxWYoS6xCUClsW7OgHbP1VCeSqihcSUyQZFlcyHSjhfwNZK5LoiQbmnMpBCY2sql8p+duc2s8tfVm1oyr9QRcEKsMVHbEiEmJ'
    'pg2oDU5OT97m1hpzxh9y8uKFtSo4hwDIzxkxJFHis3OoubVmfq83zV0/WlwSIgkrKZhUDCUVPT2FTKYqAFwoZXbp+SVqEd5IksxX'
    'G3CQltQEcC3Qz1dyCQpOp/fyzo3E5qXNe7XYjDyGle1QKBUVixQl26pnm7e5tXDq3kxuzlcfvJgXaVVtLFCZUO08kjOdt7m1MOB8'
    'swFfv4Fl6fC1XYtk2rwWW7JIp56EXNX+h2jaoGm+ZdkieWHW+AZB8mo1HxcNV1yrZBtUFjUtt5xqggXZKQZF0ETrCisF56EZZ8F2'
    '9Q0n8KLxKpVqijwWNOXH9IUzVaFWW8sma5jim/gFRme5EbTkao8C1rHwbBs1F7EBp5xKoprPoNXcWqPrX2+avN5dRGl8BNuYJEEq'
    'DMQuQJ9Nb3vrVprRWFm4ejETLKn5DEaibNov2HrmsxOJMZtQpQVdPzKFQV8gcvCNVH26WuKgRRkr2ZJlk49dTi5w5lhob40nOL18'
    'uAu2uus9gsu2K3HDBWotbFr9me2qJBbXeskGnJFo+Ui60Yn0DfPLS34jtmWMkmoySTrXks80wstbq4SsbxAqr/alUB6bcoxKdtao'
    'Daxm0+vp3K/Q3FrjOrp++17vRSFZPI5MgKrVTl4BG9yZgGXbV4zRTDa91Q+2hdX88uEunEdytV+BFgQsG6+qmkghxHbkEJ6dR82t'
    'W5nal87f68dbFj2hPnnCXFTQ9eDTWBx3/E7MggpZVrr0v2G8fD2e66KBozAno3MSO4FtQs8M7Ze3FnCV/nhHGael84g4mXJkMocp'
    'DIamU0/35Z2b+fVfLUAFFj1l2XQjO4DZuFQyn0vPl7d+J3vd9SYOXgy3QgBbs7ZcEZPpu2eOhebWwnLmm/HqagWYadFRhqnWUpRK'
    'SpLz6YDbW7/P8Xu955d50aIDkhVIkyMJ65nnt7l1s/ldsuhcv4Hz4gY2yViMS6LklsizATe3fqdwSb5aI2RZ1n+xsJogZYu3sJzr'
    'v5e3VpnsXqz/XiqDVzvLWJdOXxMhc4WESWpyd8LpadTcWnX6Xu1f+IbhLgpXpssXQRIx3d6kCjoLvHKvkdrMarZB5xdo+3orPuv1'
    'fF4Ou0IwZaEamTBLOvOptLfWCBzfEHa1Xhv8i336y8efn/ZB7V8n08M/nj7/46cnz8pI76cckPfv/uOjPckvf/PIfgiu4ft9wsnZ'
    'RXq/T3g5u8jvU/PpHP2h7C+e/6VGv1Pefwj+tE6Pef6dEI4H9l968acY/T5Q9K38/kNwNRwVyOFhLy5r8FpsNoOvreFoMRqZacsf'
    'gqsYjRcp+gKOfyxHfyvB02I4YRjPGNbgJVCKnpYgeuUUjoyiOSOOppdyODsk0YOFQzM1NLpao4ngFDwYQ/RgHG4wkyGDt8AczA7n'
    '8GslemF2uEVPG46M2232F0foPv/uDCQGrrxDsslnZ9jPn3/bgLIB5bsHiq3VD7yrhDVP/zhZuBtZ/hiyYEsW3rFk2cjyErJMr6sA'
    '+hxdvK8NMX8UYmhXxEMZAsRMByfUfPjT07sba16bNdSyhnZSC7+QNfvjoxDYEr74xFuDjr035IoRdPwt5R0XI8Xl3VeEz7SxUvWA'
    'i4up+T4otH8roNnGcPmAr4wj3Hm+mHRwxDuqSeiucLR/mckD6C5f5j1yiVsuoUmpgCu4ZBvSdiQHXNpTyw2yfDnJvyeg9hs0p1wa'
    'LKwj1WHycyAizgds1toevzO6cMekVHroMv1Agrsr0TU9BlE6bP3TbxoyjHdQcirfL8MMFzlRWcGw/cSzG8cvF+cVMIOdEhTswIx2'
    'ns+fXwdmh4WHGBz/t6KafW/NUh+BajmiGggnWIE126yVJHewZtNNhcu3YG3/0oVzy87VfLPNmwDyDfjGnreCXb55XBr2+OaZ8y7T'
    'dvnGnPUGfLO3JkbhdXyjHaoKfL98syWF2d7PKr7ZHxcUWcG3wzHFtRXLDivfM/FYtQM6k+lM65fXA50NhZnpW0G3XyemDDfrZCYe'
    '7YCpldq/a+LtjzQterEJZ/RJiz6vH+X5HC9Hnyd6cdEO+tBdz4ovRN9BsCn2CJefkHkasKZSvpmBNp0ZlG7AQPsmid7YrLboFE3R'
    'gWDy+hHUYyDtKmquN4CgfZO9NlwHQZs7TZC/XwgaXZKtrnUQtPlCqnUtBIEDWf0AwbTzWLDSYSDsqkqrTtyOgWSLSALhYz0DaWdC'
    'K/UQaGJRBar3hkATUuwE4xiB2iLQTjSsEiFw+rKszrPLJTcfhpAl1Q4LwVgs7Uk6YKFtW60kHRbawiIh+GYW4g4T3gKF9kWI3Ech'
    'QW0tOI5CsBeH+aD4d2HIqfIaGE6/WWuhZmscqUgIqa6joiehYKv6fD9UhF2xQ0NCKh6Mnim1UuABj677uNl/FR7tlJtkgBiP/sYq'
    'YRePoFDq6+ERTep1u+K349FJrtwVEb0sYUV6FT4elHplbUXQW4HSZCvybO0QlOUclGVXxLf6Qa1oQekCVm4F83lFJAj2kC8IyAer'
    '1sspibsqNXGHkmmXC2j+Zkp6MRksoVVwD5rJWnf5LmBWU3JxIfHyw3hcOVpSD5y0K7VmDsHpJfXssyNwon3cj+1V4HSBUdoZOoAT'
    'TVcCWmkztInIud0ea8G5dyVXPxYvv+l2BE0ZAsF3Jqj9foKWkQeC2mSmSBxbICjWwFhyoCbusp30PSU77UgU4fUIOpUnaa29VxDU'
    'ZCsS6QE07bBo+zs3Ayi7FM/lWwG6Z7EXAmhZPEtUBHzJipmk9ZKkyZNn+iR1UzIFq3E+rgtwoH2bSOXZ+7KSpeB58K2+KvaYiAo1'
    'esyjKUZKq1eNkGqPmCgICZmVkWLHXe4h1Q4YteOqh1T7biLpI5W1tif5hFTbbCkdNbsOUg32uBKpdkzVnLiDVHvxBYRfjtSyc7ub'
    'RhNyBVLJna+BXnMrpNrWRiEeIBUT1NJBavIqq+3dMVL366d0kEo7rx8dBb+UXRY76qP5HyD1IKCBSbrNp+TgXWKTgltT5fENAfma'
    '+lbIamLM4a4HGxoRHx7w5ZDdn7jaLPcha02YRG49UNexFjkF2K5HiyV1hFa4yCzQnZc5GbA2eYXi1pg5L5lp2fAh3e+EtbATyDEy'
    '+DD3hNxqxnlmlZ1KrYQm78VeOwoNoEue61JeDl3hXDVE22zzK4BAPejaWSSJMYCuLa1SO8fYjJiUA2PGxFx7rUWLjJhram3OsJK5'
    'RlWvYtNlLgEEHvh6hFLOtbbQ8oWknAi68N1vGdM6WyF1RGH0MK/ArX4jCntRn8LahbAzEVvJ9QhhhSR1LYSnkvUdCJvIYLiKQn7s'
    'BWctfAWE7fHIy0PEEHbvgrB0IJx2he15IwYfQOQe2OZ2D8bGhcQZOjA2GJVZdVsFYzurW3PyEMZo2kVpTULXwNiWtaRWUOBZomNF'
    'gg6NL9IzxA7aVDo0Vt8+OZQ3n2mMOy6pygWNjWFsX9ynsTvSS6GQxgKH87GBcfbquUkGMEb7eNWXwhh8O2aqAxobbtlbQXRobKeV'
    'v+6AxmrbjsuIxoYab40S0thP+8xjGBNpWgljr5PnPrcYxqYaMkLtwtjkfW9eE8DYTkk71nkEY9syqm1kzxDG4FXu2nCLW8HYO9QE'
    'mUknMDYtpLXuH40MIoEJZAnGprJK7cA4m56pUcKJmE5IkK9gsR/5KRDB501kQn1woMzvp3gHnx6L7Wx2T3DI4kO2QRt550w23e0Y'
    'e9VCWXZMSXA9lH0/6SoogyuRuoLJe3LVwMPyDGfnoYZwNh5Ekt8RzhcZLrYa6qxeN3C2tySxWPrM5skyCeWCzew+sPhc59nwqNQa'
    'VrLjMk0lvEM48w6890afzSa9BE6RLptt8x8BGrPZeFWk1A6bvf7aLGmfo1ncvMA4RLNxEDRE89TW7rQj2QmUTXoBt8CshLJ3ZImg'
    'XGwm5oSdHpQNQ+pmyxbK2StKUBlB2baMvaO6CsomYFT7ydeCsr1630FdKJvAkajdYEffmZh6yeugjF5pszX8HKAsXtcux1QGdmF+'
    'PZVdTAkituS4/7zeSQxlE61SStKDMk3QoB6UTb9whSuisn0SpXSgnO2gmIe6Csq2i0FWQTk5J1u31ZjK5KbWdhc8UxmSN+NpqexG'
    'Wk0R045Ypkssm4bWoccUv8wJx1xOHsjGF1iOsDLzGKu2amyelJuCWWMe+0IplftAdm9Qyi/msQfYcidAYLKFImMomh94jC5rtGvB'
    'eGxivakhIx6bFO7RU1fwmFIqcYz+IdvBJN7W/KBHHynkEoLZA/Z5CObkvmiVEMwJtOIIzLZtMsemi4PvI0ErqaObTqkKhMfwrQi9'
    'N8JVVAgBDVMdUOoAev9hBtoXVDwF9MF+SzUIRTiSGpR7gbCmrypEloxsShrFHtoFTvsGY6EuqG2KWrcQnb4m9GLWMaiTe8V7oLbd'
    'wsEp66AOSeFsyyh0hdzs3QBygpdCuuy8KWB8FAwZbYeeahCc8XxyIXCOGA1GQMg0YPRFYhTvMFfsMNozEkG5z2gPMmFpPcEjSLvg'
    'gUkDSKMnG5YaQ9pU0MyxjHbUwSTlF/v0wK19s3+3pbTusswurpjSHumAFFHaFB8AGVPadlkg/Q4oXXZaesETclRhTR5A7EDaXi8E'
    '2opBWk3WoQQ9SKufKRobkKeQRZjtoh1Gu6BCQQzCkdEe01cCRqst55yhy+gDCAu06+lKWEPat6MNYI0pty6vE1ijr9B97epLWLsm'
    'WQPbwvEMc9NZ7tDadBsqgdDtfMhUoUfr2StQWsX9iO3k4l7uGaBxV3NtPRIn2HYdhEkjbOOO3Avfw7bXRENag23y5A6QtdhWzDVk'
    'Sg/bOnWMgPXY9qbVrh11se2F3muEbdeiMdLgj9i+yPyynV6xIwj62e9NPvrY9gLkuU1nGmLbUM/SOjazg3TqgRtj2y7UGht3T7dd'
    'wUpwie05diW3bp7q1hmqlHoWafEGGZ0XBLObM+Ug1wr92BPFEb+nDgwr8W2qkIzxjVPcAXXwfRAmSwa4wLd4ei2WHr5l580Tcwff'
    'Jngl6sHbffBQY8fGc/GGRG3yG05Kf50DbXvwdlMYBvFCPXjvQxPSvPRPP3IGJVWuIcbTzoWEPMC4t1bxvwgwPpn1RfsYt+M1h4kX'
    'pj03q8Jm2iQ5Yh4S3H9T2siiPcFLgU7wxwxwNlEXBgB3DEuuEcBNsyoGzx7A3cSpdQ3A95If9AB+UDOD8GcHObi/U/ok3+ePFQrs'
    'IdmWom3oeAv0kV48eD6FIiAfz7g6+eACpNu8EUd4OiL9IqMNp7j0DtKT+4RiVWKefxKsa5GO2toPs6MVgDJ1iT7FF3MYp3zcghk8'
    'wiIkOmZofUU1flKYNjwNJXHZKRTlgOT+TrGMSZ6prDKXeDjFnCLVI7mX7C3MA5Kj94jg3JDczsHcNWPzrkLt+Jkn7JkQ2WW5ydKY'
    'OsfAcfdx4tathjTVgWGkIcvtJGFqo6gwz5sz5VbeO0DdTxFuw+LxFFSOstKBuieJ4ADqPs2KJYI6eup37kI9efx2bEnpQN2mFucw'
    'kg7U3RWR22R0h7pzzgOfBlR3USy3FZZOqO7ByaVEULdvz9BaS2hS84otvjjGow/1yblbZAR1F9yDKAyaUgLcQzKCOk8pqxJAPdtG'
    'VKo9qM9GMg3ypNVHC5k5j+meC0LkoXTXoG21kYvyIlnPY5VVunTfhxS4aNexs2QKMoCHdN9HbARhfOFnZnlBUg2z9J7FhVQh5LoH'
    'YkjrtexznSefsg7AXnbewT0Cu2nM6q6PEdjBDgVYR3Y7LHhAdixzHHYf7FNsdLngumsxVKjH9SnCu0PuSaws3iC5w3UTs1ONrZnP'
    'XE/e3SPguqfOUOdE4aNaYmJtYPnIh/2ZwMMmely3MyfJgOuewapFL7luwldSjF2yswMza2lj6mesw4kSHGKdlRlXYR28MdsI6+7I'
    'oFBUN9AVVtEh1Zlqa8c6OjMJoNV6nrFuWgKF0X4mHdmWXYt1D6BUHVHdnkhyYHenKUQ2lTLEugkLObWLarJqF+/VOcK6m9OYIqpn'
    'VxI6p9GR6p4MAzHV3X048nCWS6pD7cVHzDZX0UDqOdxU25ewkuqpeAWsNVTfWw4SCVBLdc+4q61P45nqNk2taNWnuqflQ+xWO1C9'
    '7jJniCIBTTgxnalPdUoQJ1yOqO7aQaIu1T2y0cSIJax7T7cEfMF1WzCZu3ZzdBddHAqAE4G8l1oP654N7tHyA6x7CLS2LxJpmtS5'
    'IHMP68YbE8ilg3Xy9BCQDtb9l0vrZcbnwAsKoF8mGTNp7Gp/DhZ0cPewPvmKKfexnriSrsC6G20SSQfr7vqA2IY1Yd2G6p3+BlhP'
    'u0EijYemUhsUe1yt9ioCLaE65zKyrof6pBoQc+5RHVwsppjqfpjXIdXRx9Pa/O3n3FsmRUdUd0sXtCe2Y31ydKCOsD6FYEroFG3f'
    'xpHnF/mNaYpzHfB8j9LsBu8oYqVIbTPtFniuORdZzXPbJuXQiu/SDTr1Ue3zHLC050ef51OUWSybTgU2gl0Fs0nKJJbW9zSR3B3Y'
    'up7kUBH7JPd4il5hjmNao6kNreHeSW6iP3Vt6FOLaYYuyvdLR0pYgMjWRZGx5cWt8KUtO4E0BfQgjV2gfpRIEP2dD5syofv4eig3'
    '+R06JHf/fsEck9yeWAYg92Jr0NbqnECumDRG7sRx0twRlfsctxmC3qf4vftAEnKX4zZFJlrgkOOMbl3rJeNQzm2O7mFBGea9gWYE'
    'cvbmi6RXgNzbVLZxT3wcQ9a2SMOE8fA7ea4XAwoc8Nt3DgiM+I0e5NkqZM5vr9YBUsb85kDJHOMb0yW+p5mw86v08T2VWEnc4tuN'
    'RbOe/XITOlMQirOIb3tK1CjQ0HTh0oW3J1NR627ow9vXSKzdL7Dbq0qwRuz28kcMHRv1AN55J8qgXXh7YTACGsB7qk3WVvwyeJs4'
    'aoJD7sB7TpZLQbZgOophTGEFTdPRNHfwe1SEvZcZBOw2BFaQrgfUk7e1E92SD/vRlK8gqVMOYGdAwC67IVPrg3B2i5v5cAxvrBoJ'
    '4S53pKJ9dpeUFFeze2+yDvTQyaZR7aTBLrvZTkgpdcju5P08uuwWNJm4w24PSksptKxMZYPqNew2VFLRHrzdJ1t4Nby9EXdqy6xO'
    '8PY40zyC90QKDYVv23c4ezK78PbNyyvpDS29p+otMKC3SxX+nA29xS2NQSrtOBQRkiZaRW+YMk2a1XKMgyZoNYBnfpPWVg7o89tL'
    'zVFsBV0EePUExhjgHtp4BcC9XmAf4DwVqMMBwL1xeoYSANykC55bX8QANzXEzmboANyVFAiKa8LkahMa21Gco0lDfu/rZZYgi4Zd'
    'BBZTjcqA33bH1Hvq8Nv0FT9KO/x2EaG0EdV7fnseFA6tKHicrHOAoz10qqUHcPDiJ7kjnI8Jbos/Mr3wPvo7jiKaAB4tuCO5cyld'
    '44mkBNjltikuYfCK72DI12D7EIJlB0INsD2lbRRcg22TAOJcYIO2t7GGNHRv+lxhDSVutx3J0LvpOYFBuYkFZmPE7KJBjCkcdya1'
    '5eTnPATX9Ggls00jbQ3SQ2b7y9A2yuPoWeGg5NxpanNuZYcRs/dGv9q6YxaY7RSksAUHuPkZNK9lNnuib+0zO/zY9OcoHUdomcLr'
    '8ojVh3wO9e4oLasPAZ85XZziMFlZMsahPs+sThBU4MQZQTlVCStDyU6xFwXp4ZmmhGtM1BnWaPqvdmHNNbpbphKmkPLYk+nWsEja'
    'djs7pBGsJac483cR1qUWigo9u7kok15Daz8BAq3x6MLMqkFd6nKa7kQ15UtgJ9vyneC3FwDbg9hdh2qBvf9JMnWmvBTY6qHBcdzB'
    'ZP0BE+96rksfB9W4YsfRGGoKYxuS94xsSiS4EtnUItuFgKAjw7yQCkYpc4eQjMyR33ycljkZzfk8LKJL7Ok9SRwrPTvkJAN3ke3l'
    'DVKb7T5Gti37BG34ygKyD0kjgOcGJZjqbHGCuHrAGNleOmQ1st1SUDrmkzKJSrljcD+NfC5UzyfphNnT6UQXyJ6zY4vUHrHdoUdd'
    '8drmypSGsDxq3nleD3WIrabTduwyMtc8gKBh3tE6QjiLwRfA9nIcgHkA7KmcI0ehJ+y6FdQusL2sei75CmB7sEDwGie7haf48HXA'
    'tvMl9yMJc85BCZZysibsoS6ix+fBeysJvorXKZkg3eG1m2O8dvELeW2nfu64KY6RXCYXhEn0XkAudVLu+LlkW5HS4bVHyMtqqwi3'
    'uD4AtOh5btoxcDAFheHxEGuhQOtpbcqTyHn4dh/XPiUQ1zo5FrYXaKuAPePaM3zyOlwfVDHy8It1uPai8SoBru3Uiw/nEa4nCU1X'
    '49qFrKq1g2tXH3I3af7Eh1A9PKCHa9uZhQNee/BxStTntUmjbbGtA68Psr17mC9w7YWuoWcMEaP17Hjt4dqzeqAbUgKc26qee1zj'
    'sTBijGs7Ug32JcC1h1HEh+aB1jnFGWYLsLbNmlRzCOtJwMrayidLsHZrZaFeMo+HSASK9gmsPda6nIeAUT3GDIBcA2v3E3nRzxjW'
    'NtCS64thnT38C+sA1rZ0M0dlqD5M9XlkJFsfKqJ66fuQ1SYQr3U/5hjVbnryDRZFAyK1JrLeWlqmNExtZl9EaU93z7GqqLMBXUG6'
    'lDY+FsT1kEYvC3t+nL8A0gYhJGwg7dYk7NiYh5C2jSOrIe0xk8DchTSKpJEdxGP+axAHl06GCVjOpRmEo5kLWqMaHpv3FAjiDU4g'
    '7cXWC8slpaeSSZ2kzDx1k53ToVpMlx0jYrjH8Dm+Jg78cxctxkbX54amNQXMnHJ53VA+wHTFObx9Hae9zU/gzKHZ1Ig1qGi5zGmT'
    'dlLPau2VOaMug6ectqUvGnDaFoUtuWs47Xn+XpY6slqLclCidcBpT0PTuB7EYUni1C44quHqC6GXZMGn6XFULsKVj58plIO4lzGp'
    'pUdqO74KRa5Go6XkW5Haa3vlcxNBn9SeC5dI+6TWqUvMgNRex1LWo9r9UQl0Jar3MSsBql2DWI1qWzmS82pUT4WUoUvqvRuPFLrh'
    'IUG17hNOu6MlVQw4PVcNORcqnjHNIMIDTHvdJC3YYtqTJXvWas8+64TD2kpXEz86ZfWPeTd6jFtvOO1FYmjAaRfla2ABTFMh314+'
    'OkzB0pRTvUaezjsADVx9p/ZFzJ45voLTB0eEnbM54LQfOkGjphNOu81fz5VkOnWA2Gs6D9BdDgrh0pZ/4OfGZNR6GMacTgmAB5w+'
    'GN0rX1jAJwrlCrQkULs9q2QOOO1qZOa1tmqNOW1fVrIEnPYK3xpktl3JaT9c6nlWdp/T4qHyscVAD7Zy14gHnLb3m2E9p5Mnvp6/'
    '9EXPoumGQT46vZ9StTCu3jLmdGLtFFwdcNpjLLnjx5zXTdIgbO0I6orQFak9SS7o0YOn+qpJdOdF2J9ZbWdfoa6duhZtY1ec1R7M'
    'lTuVLCfdQ1iky2pEQR2wmqfmTRix2uNWqNQBq9UIUFrbIPna5ARCA1arSqKrWF0RygDVLmZcWDJfhmo7v891JZrlIXvBhbqBICrQ'
    'RrbRmd9D8vkhsBx7Hbl7j8HXmEFXodp3IXdiUvJpVQ2pGS9R7VVBO6G1POtlqqm2efDzlsum5uhKVJcY1S5KeWZ2g2qvbREt5KtR'
    'bcv3PG+4j2r1uICehTr6+efKEpqDMLolV6KUOZptTcQe1ZRyzOiccLVpGrzqPK1GtHimKA8JrUxBedpZRyWBICh5jhXilNvChwhn'
    'NkOWSJr2JnGRy+4Y0GC7mCNAT6EbcSQVTieZprjMD3pXI1NXsQ4AnV1VTGGc3hTgl/MQ0FWi+tbuubH3qH1Ae8YQJL0C0B4JI1wH'
    'hE5TXBasJbR7jfjiY7MkZNKHQD/EGoMosFNPh5SkeV2W47G6dARoFwJoDaDda1QW8Aw7YfecXOBZjIgaGwqPbkRb8W0p0SOeq3Jc'
    'ZGqA5xpFfXjRmTaB4rASFfAmBg9vdFPaDvN9Ont/Xk5yFZ7DYuZjPMMU77+Szik2CO3pXBE7rXGGeE5HQ+AKPOuUpSQDPk9pIaV2'
    'PYfFI+g6fHadds72DI3SUSvJI59Vu3j2GK5cIzpPqSZxWU+c3pLmOOBqonOiFNt98OjVkFo4prNpqDiKoi5uWOYwDcajszvRPQc8'
    'CwpckwijXusHtINngwFR+5Zfhmea2pS1eK5u2Odu8qL3ruEOnr3WvbT5+It41lSgZ+rw2uWQVuHZ491hEJd3VJyhXuJZp7BtHUbl'
    'Qc6BPD9vN8osK12HlKI4aluoqYPn6uUEtd6Czy6VtHm5fTx7SgDMCVhr+WwyCpe1wdPZTueyHtA2iyGgPccWeXXhEP/GWc5dAWgP'
    'JZ6rZceAnkwubdV0mP1gyNDuxmdAp1J7gPZkFw9ijAFtWmtUMelIaIqikI/59F4KPqoWMlWkKb3QaS/eiDTyGaoHDUtIaA/hy2UU'
    'Ou0lUBmiSDwvhV8gVvomQvPUOP2aRBevipuLdKM7OKoL/xJCe9tQl+kvCB0+SjnulRyEcc8OaG9hwyvh7Isotaf8Ma6DSuAyHcHZ'
    '21vzMAgPvRdPu/Z4Eg5Nptax9AwZ2nb0RzxrWO9kjOcwNdG0yPYc7FDpOjADabuYB2Q2FV8JyjoyF+9rHxfYWgRzwtaKtGjXYCbo'
    'gFkF8xVg3oeLcVAacABmO5EYYr/qEcyag0xgmB1fUoLkzuccchDqWTamDkIt8o9gNvGCsWvZYAj2OM6LJnPQ6fbo/6s25KjqKnuw'
    'FeUhmCsEfef3YE4wG1sCMIcrP83hOzJAMqvgNeksJh5xytxFcuUalCJ5EZKNHrSKyFBS6hHZE3o1ryWyR5REzJ0PXW/SsJLI+9RK'
    'CGs1zd1UShtOyFMdTHvVcQGIo7mZc239y3ya6VNKvgjyHhMZo1IfzEE3uhsS2X5BZo/2y4jsxX9V81oim66odT2R4SRaYpU30CTl'
    'kMjhby2i2BT0tArF3h/TPoMDFrPrpG2+A8yauXd+z10/IGLQVvuZxV43r8viagzquwEzSGDs5ed1L9hhMewmPTpCscmLNHIClp1y'
    'FJN9FAJL0Jx3AGI3HiPoAMQ1dUL6F0FsR0ZQ0W5+QVQDd+QLOOyeec3rQFxNbeeuaJyytDL8YihdPtbmbkGcT+qPrQCxN5wI5u+Y'
    'n1KZWrcZ7xVzmgqFjGI0VHTIYRNLzkOVFzhMYckl0CyvymEEbt3+Aw57PTckWMdh7+OuzOs5PDVTDfqBL0XPUVje+koOexGWOdzn'
    'pRwG78IpZcBhD8sF7VmTq+e7BZFksz8YKEg/OslDwdbhicdDSnPqh855CRPtcPgQ6j81yWs5bEd0orY2muHVe74WGjn7fLw1aQfE'
    'XkQH24SvEYmnBjjYz/AOsThAcHh9fiuFsBVmXkZfoot8/QX6eqZGah29R6ux27jW0pf98G1NfDwXk0hRrOUSfd1bwmF/gcOU2OKX'
    'kL5eNazjwOHZNZw0Oi5O+QtT/M/L+cuRZSJ5cfFX5W8ptfV+DfgbXR+Bd2oJs5q7ns+T2np5C9y1s0GFbshd02Ra1+mQu/uKXDTk'
    'rkaqB3RYciCux0GXNjT8JKmEAksCPnv3Si+nhL0gPMGAuJ4MjOciGuaL1oraENfbvmCPuOFIj1EoBXiV1BtC7saQzba2gppOyzkj'
    'Jq0EuBxDdsqSCKqOzp5exhxIf2PIZlN5S0/CLd4hI61m7OE8FlP5Ywk3tb1NeK9NY53N+zFixc3RrTubz3LUWTKsQGwOaxzlwLFy'
    'U+OvqfKt4nRDxHrJwbyesexFR4OA3DFjs2dM6M0Yu0/7X8dYZ0unt9BhwYhXbw3IvcTYyhI46J7bArP2LL1eOQKll1ztFS+0NbDj'
    'aeysEVw6iJ3KGV5UVZKpPzbGWYwLiHW8pILfG2K9oUPgjl9GrGmprSK9gFgX0CAoWjQb6wRSWotYW3YIqSfHVi+C1EL9JYz1AC+M'
    'jbkm+cdSrCfOSB1JsbqzA0HHiCVTxmQFYiWsSWQv+jUR61pHKvhqiLWFKcxXiLG+74MuSQuIFVMdM9wQsRKlFA8Ry57kNAwWVk88'
    'rboSsfZCcpAnP0soKUnXbuDN5oB7YWiyqxDHoZ0YGoXPs2/xNMQTgM5TBdB70xePb70Ksd5WJn9viC07yEFBusVqQgVSII4uEdbE'
    'wqBu6BwNo5V5LWG9sCSF0b/Rg7wErY7QfO4IfI5dyEHeEB+skFBHuc7Fu/zQyELrUWFr7ANhBp2pCfS6ZDVyM7wiWT03QtaTVTy/'
    'c3UsmUOr5puRlaZEv3VkDa/PSFVNa4nqZxNALzVOPL+WahepVYOAIJyjoRJU7LvETJYJWsqeBmUCXKSQTkhF7pQgXUDqIacV07nO'
    '90cjtXoHmdZzuMxUL/lYVjLVQwKw9FIqxLu6tHmpC0wtO5MhgySFb4Cqu+gukraP0bpSqPUUcm/LcOd9nIFUkp6XlFlAaZDhxt5U'
    '4VVdXeR5160l6IYoNXkjrnQ7RqnaTgZaa2stUyEDuh1KTeSVm6HUgwtT20lygaVeBLZIz601dZHtGgDYVKXaC8GtJ7U/I5QmlFZ9'
    'OXq1AIMXPfknvEz9lSTFqRisfjckDa8vFpHXGrz0BYZmr7+PvUCu4umnuJahdefBQXBbhqaEWAOGsjdpDFIzvomhiHpRRmjM0Box'
    'tGJQ6OmGDDWxWzSXV2Noth0FcYnsMUOrTVZEwyWG1hoUBrmWoe5yrnozhjq0Eqw1ohZT0yX1wmWLd0VL0mWoisYQDX/xGF2dNKgc'
    'P5vIAGvg3pqeIaeMV/MTEc4rTN0hP7Gm1tC0wE/xnkDai7+qNsMqq/gZsulKcnoTuNwe0gdyZq+lGXSy+wZyegMybzDwYnJykCFm'
    '3CmBf+Cm5KxRbv8NyWlkTmtzD0I2jpnpcYioN2SmvflyQ2Z6qmxZycy64xLYEXCWLTiwBuPsjvNwKVyJTI9lL0E62SxMekpiTMwp'
    'KFiDUjzLxJzSs7neOzHtfdNqYmpty4ZQZ/C/FyrBxYV2YR1QKbbqSquyfBsqWbSu8CZxkK3lz5XhNVGZvb+Avl5MlNfTxrjmxA1R'
    'GV6/EpIG95SDIIlrIBk+1wCP4fXebM9M9OQJWs1ExTpgYsm1dsRI30oc1BN4ERQTXvqd7lANj9psjpno1RBY5HuDopf4wjbx5gBF'
    '9bIkQLeFYipljfgY5Eu5ZQrpNZnoNb64neMbMjGbMsV3xUTFIHPh+2VilWACF1Vr4TJQrUvmNpL1yES1H8QrmOgd2emidO69MdFr'
    'faeg2MsYimWHGnW+/MOhGMXf59mikyrdzKHjscYlCJIaM5EiJtZS8+sysUog1t+QicBU6x0xUTwNHO6GibIjCWwiC0z0Wp068NYU'
    'rkAdJk4tSXl1KJHX5WgDn+4PiUpS18qJblkPMqH/eOU5l9SVE6vRnyXfDoreMbquhGKQUFR2muVVPTQ6NaB8vYAhz3vtdHv9bqGo'
    'kvCOoKgCVVdCkXZcZBANVJiCuzMUvadyWU1FxMgsem9UnPpoK6ymonJQSe+PpqIXDdTYpBh+3ZU8hF3loFbaAg+D7J+6y0iv6nfx'
    '4KqgieMNeWjPT3eEQ/WuMnQ3ONQdSNKyEofslXSCLPb53CoUvAKc07IzKcnqrMljwa37pqHXBlgVFRle/4M5SN7AoYX67TmYpQbd'
    'CsYcvEzRCXfRLQlYq0h5RQImTFXuCoFahe8IgTnXXFci0KPsuOdN8YagWHsuZm/rmolXE9Ck7OAX7w2BnrenyPeOQPbKIkEc5c0R'
    'CCWqSDdGoP6+CKxeEGdVZeZ1CMSddyKCO0Jg8ZrE+Y4QWHNZ6zxxaygFbujZLFAwCGU9IlCJCFYi0B0nQTe9O0SgCie4dwR6we+o'
    'FN2NEZh2JQU1fBYQWH5HBEZ/fUP44RGu9wK/MvUBvhP4FW8vgWujsl1x7guA3soUg86sMsuOFBVkXqKfl4G4f/p5FavA5HBv9PMq'
    'BtSmYN2efoy1rPWN1EehH+xK1Yp3RL/qzYL1juinWdLaAOuy8zY4pUO/4mVBCnTpVzEoar5IP1UIYsjvj36qQQ3re6Of7lJ5ffSl'
    'nGClGySnx0FfRsrlrtBXJIip/17RV70P9mq11wM2UqC6Hl8BAPdiBsWmVINmhUuWP9IURCneG/pMXyxMeP/oq6aO6uvTj7C2yfoL'
    '9IPHoR9wxbvx/IZf9N1yL2eSvJp7FWpQPbIz+APxTE3GoDroIvG8cA89APG0BtER90a84s2YXj/sxZtrBoFSC8TDRyGeazhc6ka8'
    '1yBezZGxbkC88PoS6xQJYXWgX5baihN3xzpPodKgueSdsc4EeKy/R2iLSfQBUseso8dhHaeUeWPdjVkXXr8t5aaIT6ir895ASpBf'
    'fH+UK94A464pF37g5nwLuzGM8caPg7c098ne6HZndDMtF3Q13VQK3r9zQr3vNm9wW4Rb4dLWdligW34Quh2Mk1za8u8b3b5vutVd'
    'BoW1/gcv/aoPkHyhuwJlXc2CN4k3Tz0svNbzIA+FN51KuW14ux+8hdeXwFZF6v1H1LlKznWT25bBJqnAWgeDPhDYYJeqtL3cN7A9'
    'Fti8QqCgPADYCoHCBrZFsNWida03oTwU2FgByga2xwbb1Drw/rlWd0TlzssA/B5cI7c8rC0MletDca2w1/rduPbgXFMJNLg7BJst'
    'V8wb2BbBpqxry4BKeiCw4dRhVDewPTbY1E5wxjv3HYQf2JB2jjTeAQZp1AtIg4dCWq5s+3BD2oMjrQoJbkh7A0jLSerK+nOCD4W0'
    'KiXLhrTHRlrZZcGaN6S9AaSVIroyp17ogZBGh27cmuqGtMdFWvX6TFg3pD080rw1q/BKJ4HwwyENCypvSHtkpKmA0Ia0N4A0YcG1'
    '7oH8YEgz5TOVjWiPSrTw+sayR2OZeC5kWusXkIdjWSZOeYPZBrMNZvcMM9vEujLzU/ThYAbZa6RsMNtgtsHsjmGmJeeVeZ5SHgxm'
    '4G/B1swGsw1mG8zuFmbejyPjytxOqQ8HMwZIuMFsg9kGs3uGWeacVuZzano4mCUSV543mG0w22B2vzCryCsFM4UHY1naiaCtvY1l'
    'G8s2lt0ty8qOUtDXdwFm+HAww6K1bDDbYLbB7J5hJlE/rgWY0WOlNwFJo2dvMNtgtsHsvmBWd0k4rczVVH6s9HOqbcbLBrMNZhvM'
    '7g1mzFRWZmlqfiiYgXCbkbzBbIPZBrN7g1lByivzM1Ueqoij1iQbyzaWbSy7Y5aF18cUe6zeAQxBUfkNYxvGNow9NsYeq1NAYmg7'
    '0W4Y2zC2YeyxMVYfqkWdiGbdMLZhbMPYm8JYSQ+FMayEuGFsw9iGsbeFsUcJ8f9g7CoAeODZxrGNYxvH3hDH8HE4xjmzbhzbOLZx'
    '7O1xjB6HYwVrgY1jG8c2jr09jj1KTP8H2GFikI1jG8c2jr09juXH4VjWkjeMbRjbMPb2MCaPg7GacePYxrGNY2+RY48Syv8Bd4QK'
    'dePYxrGNY2+PY+VxOKYJMm8c2zi2ceztcexRgvk/0C5pLmXj2MaxjWNvjmM1PQ7HOCekjWMbxzaOvT2OweNwrCDnLQx249jGsTfI'
    'sYcJ5+cd1FK3tKSNYxvH3iDH6HE4lpVwC4PdOLZx7A1yjB+HY5VVtrSkjWMbx94gxx4mnD/vCKFucbAbxzaOvUGOyeNwTKps7soN'
    'YxvG3iDGHiacX3ZJk2xhsBvHNo69QY6Vx+EYM9ctLWnj2MaxN8ix+jgcK1Bp0ys3jm0ce3scg/Qw8fy6M47Jlpe0gWwD2VsEGTwO'
    'yLKUtAXCbiDbQPYWQYaPA7LKSFtm0gayDWRvEWQPE9JfdgSiWyjsBrINZG8RZPw4IJMKactN2kC2gewtguxhgvrrLslWS3Hj2Max'
    'N8kxeRyOMVXdkpM2kG0ge4sg08cBWQFOWzjsBrINZG8RZA8T1w9pB6XwpltuJNtI9hZJVh+IZFlQt4jYjWQbyd4gySA9EMkqKWxJ'
    'ShvJNpK9RZI9TGw/wI4AeIuJ3Ui2kewtkgwfiGRSctnSlDaSbSR7iyR7mOh+wF2SBJtMtpFsI9lbJBk/EMmYOG+JShvJNpK9RZLl'
    'ByJZSaVsmUobyTaSvUWSPUyEP9AOCm1msg1kG8jeIsj0gUCWs+YtV2kj2Uayt0iy8kAkqwRlS1baSLaR7C2S7HFC/HlHSXBLVtpI'
    'tpHsDZIM0wORTErKW7LSRrKNZG+RZI8T4h/9+YawDWEbwh4UYX/5n/8PuIeToQ=='
)
JSON_PATH = '' # Optional: exact path to your exported JSON file
# Prefer the current Colab export; use the included example only if absent.
import base64, zlib
space = getattr(bpy.context, 'space_data', None)
text = getattr(space, 'text', None) if space else None
source = getattr(text, 'filepath', '') if text else ''
source = source or globals().get('__file__', '')
base = Path(bpy.path.abspath(source)).parent if source else Path.home() / 'Downloads'
filename = 'chapter4_animation.json'
folders = [base, Path.home() / 'Downloads', Path.home() / 'Downloads' / 'Chapter4_ABM_package']
if bpy.data.filepath:
    folders.append(Path(bpy.data.filepath).parent)
if JSON_PATH:
    path = Path(JSON_PATH).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f'Explicit JSON_PATH not found: {path}')
else:
    path = next((folder / filename for folder in folders if (folder / filename).is_file()), None)
if path is not None:
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    print(f'ABM: loaded external simulation data from {path}')
else:
    data = json.loads(zlib.decompress(base64.b64decode(_EXAMPLE_DATA)))
    print('ABM: using embedded example simulation, not a newly exported Colab run.')
assert data['schema']=='chapter4-schematic-v1'
assert len(data['agents'])==50 and all(len(f['people'])==50 for f in data['frames'])
scene=bpy.context.scene
old=bpy.data.collections.get('Chapter4_ABM')
if old:
    for obj in list(old.objects): bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(old)
coll=bpy.data.collections.new('Chapter4_ABM'); scene.collection.children.link(coll)
def own(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o); return o

def mat(name,rgb):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1); return m
floor=mat('ABM floor',(.48,.55,.61)); room=mat('ABM activity zones',(.67,.73,.76))
pathmat=mat('ABM circulation',(.18,.28,.36)); trim=mat('ABM furniture',(.46,.30,.18))
white=mat('ABM text',(.89,.93,.95)); skin=mat('ABM skin',(.78,.58,.42)); dark=mat('ABM shoes',(.08,.09,.12))
colors={'normal':mat('Normal mobility',(.08,.55,.88)),'reduced':mat('Reduced mobility',(.94,.58,.11)),'very_slow':mat('Very slow mobility',(.68,.27,.77))}
flame=mat('Illustrative flame', (1,.16,.025)); glow=mat('Illustrative glow',(1,.68,.03))
def box(name,loc,dims,m,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o=own(bpy.context.object);o.name=name
    if parent: o.parent=parent
    o.location=loc;o.dimensions=dims;o.data.materials.append(m);return o

def sphere(name,loc,r,m,parent=None,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=r);o=own(bpy.context.object);o.name=name
    if parent:o.parent=parent
    o.location=loc;o.scale=scale;o.data.materials.append(m);return o

def label(name,body,loc,size=.55):
    bpy.ops.object.text_add();o=own(bpy.context.object);o.name=name;o.location=loc;o.data.body=body;o.data.size=size;o.data.align_x='CENTER';o.data.materials.append(white);return o

def line(name,a,b,width=.65):
    a,b=Vector(a),Vector(b);d=b-a;o=box(name,(a+b)/2,(d.length,width,.12),pathmat)
    o.rotation_euler=d.to_track_quat('X','Z').to_euler();return o
# Stylized cutaway platforms and zone furniture. Not a construction drawing.
for level,z in enumerate((0,4)):
    box(f'Level {level+1} platform',(0,0,z-.25),(31,19,.35),floor)
    for n,p in data['nodes'].items():
        if n.startswith(f'L{level}_') and ('_A' in n or '_B' in n):
            x,y,z=p;box(n+' zone',(x,y,z-.045),(6,4,.1),room)
            side=1 if y>0 else -1
            for dx in (-1.9,1.9):
                box(n+' desk',(x+dx,y+side*1.3,z+.38),(1.15,.7,.76),trim)
            label(n+' label',n.replace(f'L{level}_','Zone '),(x,y+side*1.75,z+.045),.36)
for a,b in data['edges']:
    p,q=data['nodes'][a],data['nodes'][b]; line(a+' to '+b,[p[0],p[1],p[2]+.015],[q[0],q[1],q[2]+.015])
# A visible decorative emergency indicator, unrelated to route selection.
for j in range(5):
    o=sphere('Decorative fire',(12.8+(.25*(j%3)),7.8+.22*(j//3),.35),.22,flame if j%2 else glow,scale=(.8,.8,2.1))
    for frame in range(1, len(data['frames'])*8+1,12):
        o.scale.z=1.6+.55*math.sin(frame*.22+j);o.keyframe_insert(data_path='scale',frame=frame)
label('Emergency marker','FIRE ALERT (illustrative)',(12,8.4,.04),.36)
# Each agent's root position is taken directly from the JSON. Tiny constant
# offsets separate coincident schematic positions for visibility only.
FPSTEP=8
scene.render.fps=24
scene.frame_start=1;scene.frame_end=1+(len(data['frames'])-1)*FPSTEP
scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
roots={};legs={}
for a in data['agents']:
    i=a['id'];root=bpy.data.objects.new(f'Agent_{i:02d}',None);coll.objects.link(root);roots[i]=root
    root['speed']=a['speed'];root['reaction_seconds']=a['reaction'];root['mobility']=a['mobility'];root['strategy']=a['behavior']
    m=colors[a['mobility']];box('Torso',(0,0,.95),(.27,.38,.48),m,root);sphere('Head',(0,0,1.30),.17,skin,root)
    parts=[]
    for s in (-1,1):
        leg=box('Leg',(0,s*.11,.35),(.13,.13,.55),dark,root);parts.append(leg)
        arm=box('Arm',(0,s*.24,.90),(.11,.12,.42),m,root);parts.append(arm)
    legs[i]=parts
previous={};distance={i:0. for i in roots};heading={i:0. for i in roots};finished={}
for fr in data['frames']:
    frame=1+int(round(fr['t']/data['dt']))*FPSTEP
    for i,x,y,z,state in fr['people']:
        root=roots[i]; p=Vector((x,y,z)); prev=previous.get(i,p);delta=p-prev;step=delta.length
        if step>1e-5:
            distance[i]+=step
            if math.hypot(delta.x,delta.y)>1e-5:
                raw=math.atan2(delta.y,delta.x); heading[i]+=math.atan2(math.sin(raw-heading[i]),math.cos(raw-heading[i]))
        # Display separation only; recorded speeds/positions remain in JSON.
        theta=i*2.399963; radius=.12+.052*(i%8)
        root.location=(x+radius*math.cos(theta),y+radius*math.sin(theta),z)
        root.rotation_euler.z=heading[i]
        root.keyframe_insert(data_path='location',frame=frame);root.keyframe_insert(data_path='rotation_euler',frame=frame)
        swing=.52*math.sin(distance[i]*7) if step>1e-5 and state!='evacuated' else 0.
        for k,part in enumerate(legs[i]):
            part.rotation_euler.y=swing*(1 if k in (0,3) else -1);part.keyframe_insert(data_path='rotation_euler',frame=frame)
        if state=='evacuated' and i not in finished: finished[i]=frame
        previous[i]=p
# Remove completed figures after one displayed second, so the crowd at the
# schematic destination does not obscure subsequent agents.
for i,root in roots.items():
    root.scale=(1,1,1);root.keyframe_insert(data_path='scale',frame=1)
    if i in finished:
        f=finished[i]+FPSTEP;root.keyframe_insert(data_path='scale',frame=f-1)
        root.scale=(0,0,0);root.keyframe_insert(data_path='scale',frame=f)
# Blender versions differ in their Action API; keyframes still work if the
# optional interpolation adjustment is unavailable.
for o in coll.objects:
    action=o.animation_data.action if o.animation_data and o.animation_data.action else None
    if not action: continue
    curves=getattr(action,'fcurves',None)
    if curves is None:
        try: curves=action.layers[0].strips[0].channelbag(o.animation_data.action_slot).fcurves
        except (AttributeError,IndexError,TypeError): curves=[]
    for curve in curves:
        for k in curve.keyframe_points: k.interpolation='LINEAR'
# Orthographic overview, plus individual level views.
def camera(name,location,target,scale):
    bpy.ops.object.camera_add(location=location);o=own(bpy.context.object);o.name=name;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=scale;return o
scene.camera=camera('ABM Overview',(36,-48,32),(0,0,2),40)
camera('ABM Upper level',(0,-.01,43),(0,0,4),37)
camera('ABM Lower level',(0,-.01,3.65),(0,0,0),37)
for loc,power,size in [((0,0,20),3200,20),((12,-16,12),1800,13)]:
    bpy.ops.object.light_add(type='AREA',location=loc);o=own(bpy.context.object);o.data.energy=power;o.data.shape='DISK';o.data.size=size
scene.world.color=(.22,.22,.22)
scene.frame_set(1)
print(f'Loaded {len(roots)} independent trajectories, {len(data["frames"])} time samples; {data["result"]["strategy"]} seed {data["result"]["seed"]}')
