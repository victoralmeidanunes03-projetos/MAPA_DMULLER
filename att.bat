@echo off
cd /d "C:\Users\victor.n\MAPA"

echo ============================
echo ENVIANDO ATUALIZACOES...
echo ============================

git add .

git commit -m "%date% %time%"

git push origin main

exit