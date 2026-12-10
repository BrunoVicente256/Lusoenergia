import os, sys
from pathlib import Path

import matplotlib
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, KeepTogether, HRFlowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

RAIZ = Path(__file__).resolve().parents[1]
fonts = os.path.join(matplotlib.get_data_path(), "fonts", "ttf") + os.sep
pdfmetrics.registerFont(TTFont("DV", fonts + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B", fonts + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-I", fonts + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DV-BI", fonts + "DejaVuSans-BoldOblique.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")

AZ = colors.HexColor("#0072B2")
CZ = colors.HexColor("#555555")
corpo = ParagraphStyle("corpo", fontName="DV", fontSize=9.6, leading=14, alignment=TA_JUSTIFY, spaceAfter=4.5)
item = ParagraphStyle("item", parent=corpo, leftIndent=12, bulletIndent=0, spaceAfter=5)
h1 = ParagraphStyle("h1", fontName="DV-B", fontSize=11.5, leading=15, textColor=AZ, spaceBefore=10, spaceAfter=4)
titulo = ParagraphStyle("titulo", fontName="DV-B", fontSize=16, leading=20, spaceAfter=2)
sub = ParagraphStyle("sub", fontName="DV", fontSize=9, leading=13, textColor=CZ, spaceAfter=1)
resumo = ParagraphStyle("resumo", parent=corpo, backColor=colors.HexColor("#F3F7FB"), borderPadding=(6, 7, 6, 7),
                        spaceBefore=6, spaceAfter=8)
legenda = ParagraphStyle("legenda", fontName="DV-I", fontSize=8, leading=10.5, textColor=CZ, spaceAfter=4)


def P(t): return Paragraph(t, corpo)
def L(parte, t): return Paragraph(f"<b>{parte}.</b> {t}", item, bulletText="•")


rep = "https://github.com/BrunoVicente256/Lusoenergia"
hist = []
hist += [Paragraph("LusoEnergia: relatório executivo", titulo),
         Paragraph("Bruno Vicente (55300), Rafael Antunes (55336) e Lucas Galveias (55053) · "
                   "Análise de Dados, Universidade da Beira Interior", sub),
         Paragraph(f"Janela analisada: 01/09/2007 a 01/03/2009 · seed 110636 · repositório: "
                   f'<link href="{rep}" color="#0072B2">{rep}</link>', sub),
         HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#BBBBBB"), spaceBefore=4, spaceAfter=2)]

hist.append(Paragraph(
    "<b>Em resumo.</b> Analisámos o consumo elétrico, minuto a minuto, de uma única habitação durante 18 meses "
    "(787 680 minutos). Os dados são fiáveis (0,03 % dos minutos em falta) e mostram um ritmo diário e semanal "
    "claro e um episódio invulgar em 25 dias seguidos de consumo mínimo em agosto de 2008. A previsão do consumo do "
    "dia seguinte não supera, de forma consistente, a regra mais simples (a média dos últimos 7 dias), e a "
    "deteção de mudanças em fluxo assinala esse episódio à entrada e à saída.", resumo))

FIGURA = RAIZ / "reports" / "figures" / "figura_sintese.png"
_w, _h = PILImage.open(FIGURA).size
img = Image(str(FIGURA), width=17.4 * cm, height=17.4 * cm * _h / _w)
hist += [img, Paragraph("<b>Figura-síntese.</b> O consumo diário (A), o erro da previsão do dia seguinte (B) e as "
                        "mudanças assinaladas pelo ADWIN (C) contam a mesma história: o regime de agosto de 2008 "
                        "e a volta ao normal.", legenda)]

hist.append(Paragraph("1. O que os dados mostram", h1))
hist += [
    L("Parte I, qualidade e sumário",
      "207 dos 787 680 minutos (0,03 %) não têm medida, em 24 lacunas de 1 a 70 minutos, e nenhum dia está "
      "totalmente sem leituras. Interpolámos as lacunas até 6 minutos; as restantes ficam em falta e os dias "
      "incompletos não entram nas somas diárias. Os candidatos a outlier (regra 1,5×IQR, z-score robusto e uma "
      "versão ajustada à hora e ao tipo de dia) concentram-se ao fim do dia e no inverno, e as medições de "
      "potência ativa, reativa, tensão e intensidade são coerentes entre si. Não removemos nenhum valor."),
    L("Parte II, padrões",
      "O consumo tem o máximo entre as 19h e as 21h todos os dias (média de 2,50 kW ao domingo às 20h), um "
      "segundo pico às 7h nos dias úteis (1,82 kW) e um mínimo estável de 0,4 a 0,5 kW entre as 3h e as 5h. A "
      "média mensal vai de 0,28 kW (agosto de 2008) a 1,63 kW (dezembro de 2007). Bastam 8, 14 e 18 componentes "
      "principais para explicar 80 %, 90 % e 95 % da variância dos perfis diários. De 6 a 30 de agosto de 2008 a "
      "média diária fica entre 0,17 e 0,26 kW onde é visível uma descida de 0,57 para 0,23 kW de um dia para o outro e volta de 0,19 "
      "para 1,04 kW no dia 31. Os três circuitos medidos descem juntos e esses dias não têm minutos imputados."),
    L("Parte III, previsão",
      "Com validação temporal em 5 folds, a média dos últimos 7 dias erra em média 5,45 kWh por dia (cerca de "
      "20 % do consumo médio de 27,4 kWh). O melhor modelo, uma regressão sem as variáveis de mês, erra 5,43 kWh. "
      "A diferença de 0,02 kWh é muito inferior ao desvio-padrão do erro entre folds (1,3 a 1,7 kWh). Os métodos "
      "de seleção de variáveis ficam entre 5,8 e cerca de 7,1 kWh e escolhem subconjuntos pouco estáveis entre "
      "folds (semelhança de Jaccard de 0,20 a 0,45); a única família escolhida pelos três é o nível recente de "
      "consumo. Com 18 meses, incluir o mês do ano piora o modelo (de 5,43 para cerca de 7,1 kWh). O maior erro "
      "da janela de agosto é a 31/08: 16,3 kWh, contra um erro mediano de 4,3 kWh."),
    L("Parte IV, monitorização",
      "O replay em fluxo processou 787 473 leituras válidas e a média acumulada (1,140023 kW) coincide com o "
      "cálculo em lote. O ADWIN sobre blocos de 15 minutos assinalou 281 mudanças, e agosto de 2008 foi o mês com "
      "menos (4): à entrada (5/08), uma vez dentro do período (19/08) e à saída (31/08). Aplicado ao desvio face "
      "ao perfil habitual, assinalou 215 e agosto passou a ser o mês com mais (21). O desvio médio foi de −0,45 kW "
      "nas 4 semanas anteriores, −0,93 kW durante o episódio e −0,16 kW nas 2 semanas seguintes. Com z > 5 e 1 "
      "minuto de persistência, a janela de 60 minutos dá 7,25 alarmes por dia e a de 24 horas 0,82; com 5 minutos "
      "seguidos, a de 24 horas dá 146 alarmes em 18 meses (0,27 por dia)."),
]

hist.append(Paragraph("2. O que sugerem", h1))
hist += [
    L("Parte II",
      "A hipótese mais coerente para agosto de 2008 é uma ausência prolongada dos ocupantes: os três circuitos "
      "descem e voltam no mesmo dia, a cozinha fica a zero os 25 dias e o consumo residual é compatível com "
      "equipamentos sempre ligados. Agosto é um mês habitual de férias, mas isso é contexto, não evidência."),
    L("Parte III",
      "O consumo de amanhã aproxima-se tão bem pelo nível dos últimos dias como por modelos com mais variáveis; "
      "com esta janela, as variáveis adicionais não trazem informação fiável. O maior erro da janela de agosto "
      "ocorre no dia em que o regime muda (31/08)."),
    L("Parte IV",
      "O ADWIN sobre os valores brutos reage sobretudo ao ciclo diário; só depois de retirar o perfil habitual "
      "o episódio de agosto se destaca. O desvio volta perto do habitual depois do episódio (−0,16 kW), o que é "
      "compatível com uma mudança temporária e não estrutural."),
]

hist.append(Paragraph("3. O que não permitem concluir", h1))
hist += [
    L("Parte I",
      "Que não haja erros de medição sistemáticos ou fraude. Não encontrámos evidência de nenhuma das duas, mas a "
      "coerência elétrica não exclui uma adulteração que mantenha as relações entre grandezas."),
    L("Parte II",
      "A causa do episódio de agosto (ausência, avaria ou outra): associação não é causa, e só informação de "
      "ocupação ou registos técnicos separa as hipóteses. Também não separam sazonalidade de mudança estrutural "
      "do nível de consumo, porque há um só ciclo anual numa só habitação."),
    L("Parte III",
      "Que algum modelo bata a média móvel de 7 dias: a diferença está dentro do ruído entre folds. Uma previsão "
      "não é uma certeza (o erro típico é de cerca de 20 % do consumo diário). Não concluímos que as variáveis de "
      "mês sejam inúteis, só que 18 meses não chegam para as aprender."),
    L("Parte IV",
      "Que z > 5 seja o limiar ótimo, ou que um alarme corresponda a avaria ou fraude: não há anomalias "
      "rotuladas, e os 5 alarmes avaliados foram eventos domésticos legítimos."),
]

hist.append(Paragraph("4. Recomendações à LusoEnergia (uma por Parte)", h1))
hist += [
    L("Parte I",
      "Não remover nem corrigir automaticamente os candidatos a outlier: tratá-los como casos a investigar e "
      "registar sempre a cobertura (lacunas curtas interpoladas, lacunas longas mantidas em falta)."),
    L("Parte II",
      "Sinalizar episódios de redução prolongada, como o de agosto de 2008, para verificação com informação de "
      "ocupação e registos técnicos antes de os classificar como ausência, avaria ou fraude, sem corrigir as leituras."),
    L("Parte III",
      "Usar a média móvel de 7 dias como referência de previsão e só adotar um modelo mais complexo se a superar de "
      "forma consistente em todos os períodos de teste. Rever a sazonalidade anual com pelo menos dois anos de dados."),
    L("Parte IV",
      "Alarme com janela de 24 horas, z > 5 durante 5 minutos seguidos e alarmes a menos de 15 minutos fundidos; "
      "z > 4 como aviso registado, sem notificar. Juntar o ADWIN sobre o desvio face ao perfil, consolidado num "
      "único aviso de «possível novo regime», e recalibrar o limiar com o número de alarmes que a equipa consegue "
      "tratar."),
]

hist.append(Paragraph("5. Pergunta livre: o perfil de consumo mudou de um ano para o outro?", h1))
hist.append(P("Entre setembro e fevereiro de 2007/08 e os meses homólogos de 2008/09, há diferenças persistentes no "
              "perfil de potência, depois de controlar o calendário (mês, dia da semana e feriados)?"))
hist += [
    L("O que mostram",
      "A diferença global é de −0,69 kWh/dia (intervalo de confiança a 95 % de −3,1 a +1,7), sem evidência de "
      "mudança. A descida concentra-se em dezembro (−20,6 % na mediana) e, sem dezembro, o sinal inverte-se "
      "(+0,9 kWh/dia). Por hora, nenhuma diferença resiste à correção para 24 comparações."),
    L("O que sugerem",
      "Uma madrugada (0h–6h) ligeiramente mais alta (+0,08 kW, cerca de +14 %; resultado exploratório, escolhido "
      "depois de ver os dados) e um consumo às 7h mais alto em 5 dos 6 meses. A lavandaria e o consumo residual "
      "descem e a climatização sobe, com compensação parcial."),
    L("O que não permitem concluir",
      "A causa da queda de dezembro (os quatro dias mais baixos estão na semana de Natal, mas a descida é do mês "
      "inteiro), nem que o perfil não mudou: o intervalo vai de cerca de −10 % a +6 % e só há dois semestres de uma "
      "habitação."),
    L("Recomendação",
      "Manter o perfil de referência atual, acompanhar a madrugada e as 7h, e voltar a testar quando houver mais "
      "um ano de dados."),
]

hist.append(Paragraph("Âmbito e reprodutibilidade", h1))
hist.append(P("Os resultados referem-se a uma única habitação, em 18 meses, e a análise é exploratória: os períodos "
              "e os limiares foram escolhidos depois de observar os dados. O repositório inclui o notebook, as "
              "funções reutilizáveis em <i>src/</i>, testes, <i>requirements.txt</i> com versões fixas, seeds fixas e "
              "o dashboard (<i>app/dashboard.py</i>). O uso de IA generativa está declarado em separado."))


def rodape(c, d):
    c.saveState(); c.setFont("DV", 7); c.setFillColor(CZ)
    c.drawString(1.8 * cm, 1.1 * cm, "LusoEnergia · relatório executivo")
    c.drawRightString(A4[0] - 1.8 * cm, 1.1 * cm, f"{d.page}")
    c.restoreState()


SAIDA = sys.argv[1] if len(sys.argv) > 1 else str(RAIZ / "reports" / "relatorio_executivo.pdf")
doc = SimpleDocTemplate(SAIDA, pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                        topMargin=1.5 * cm, bottomMargin=1.7 * cm, title="LusoEnergia: relatório executivo",
                        author="Bruno Vicente, Rafael Antunes, Lucas Galveias")
doc.build(hist, onFirstPage=rodape, onLaterPages=rodape)
print("Relatório gerado em", SAIDA)
