import json,html
from pathlib import Path
r=json.loads(Path('results.json').read_text())
q=json.loads(Path('quality.json').read_text())
def n(v):return f'{v:,.0f}'.replace(',',' ')
def money(v):return n(v)+' £'
def pct(v):return f'{v:.1%}'.replace('.',',').replace('%',' %') if v is not None else '—'
def dec(v):return f'{v:.2f}'.replace('.',',') if v is not None else '—'
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+t+'</th>' for t in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def top(k):
    g=r[k]
    return ''.join(f'<div class="row"><span>{html.escape(label)}</span><div><i style="width:{v/max(g.values())*100}%"></i></div><b>{money(v)}</b></div>' for label,v in g.items())
monthly=r['monthly']
months=[k for k in monthly if k!='2011-12']
peak=max(months,key=lambda k:monthly[k][0])
def jan(y):return sum(monthly[f'{y}-{i:02}'][0] for i in range(1,12))
def heat(v):
    if v is None:return '<span title="Période non observable">—</span>'
    return f'<span style="display:block;padding:5px;background:rgba(61,220,151,{min(v*2,.95)})">{pct(v)}</span>'
def cohort(j):
    g=[x for x in r['cohorts'].values() if x[j]!=None]
    return sum(x[0]*x[j] for x in g)/sum(x[0] for x in g)
coh=table('Entrée|Clients|M+1|M+2|M+3|M+6|M+12',[[k,n(v[0]),*map(heat,v[1:])] for k,v in r['cohorts'].items()])
clusters=table('Groupe|Clients|Jours depuis achat|Factures|Achats cumulés|Part des ventes|Inactifs',[[f'G{i}',n(l),n(a),dec(b),money(c),pct(p),pct(u)] for i,(l,a,b,c,p,u) in enumerate(r['clusters'],1)])
tests=table('Groupes|Silhouette|Stabilité ARI',[[k,dec(v[0]),dec(v[1])] for k,v in r['tests'].items()])
pairs=table('Produit A → Produit B|Achats groupés|Support|Confiance|Lift|Achats test|Confiance test|Lift test',[[html.escape(a)+'<br>→ '+html.escape(b),n(c),pct(s),pct(p),dec(l),n(t),pct(pt),dec(lt)] for a,b,c,s,p,l,t,pt,lt in r['pairs']])
tr,te,actual,pred,naive,mae,cap,med=r['future']
css="""*{box-sizing:border-box}body{margin:auto;max-width:1020px;padding:3%;font:17px/1.6 system-ui;color:#0b1640}header{background:#0b1640;color:white;padding:5%;border-top:6px solid #3ddc97}h1{font-size:clamp(34px,5vw,58px);line-height:1.04;max-width:810px}small{color:#66efbe;letter-spacing:1px}nav,section{display:flex;flex-wrap:wrap;gap:14px;margin:20px 0}article{flex:1;background:#edf3ff;min-width:185px;padding:18px}strong{font-size:clamp(22px,3vw,30px);display:block}h2{font-size:28px;line-height:1.2;color:#2541b2;margin-top:2em}a{color:#2541b2}aside{background:#e2fff4;border-left:5px solid #139270;padding:18px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px;white-space:nowrap;border-bottom:1px solid #dee5ee}th:first-child,td:first-child{text-align:left}th{background:#edf3ff}tr:hover{background:#edf9ff}summary{cursor:pointer;background:#edf3ff;padding:12px;font-weight:bold}details{margin:12px 0}.row{display:grid;grid-template-columns:42% 31% 23%;gap:2%;align-items:center;font-size:clamp(12px,1.6vw,15px);padding:6px 0}.row b{text-align:right}.row i{display:block;height:12px;background:#2541b2}.row div{background:#edf3ff}.chart{display:flex;gap:4px;height:228px;align-items:end;background:repeating-linear-gradient(#fff,#fff 55px,#dae5ef 56px)}.chart button{flex:1;border:0;min-width:3px;padding:0;cursor:pointer;background:#2541b2}.chart button:hover,.chart button:focus{background:#10996e}.axis{display:flex;justify-content:space-between;font-size:14px}output{display:block;font-weight:bold;padding:10px 0}footer{margin-top:42px;font-size:15px;border-top:2px solid #0b1640}select{font:inherit;padding:5px}@media print{nav,button:not(.chart button){display:none}table{font-size:10px}.scroll{overflow:visible}}"""
bars=''
for k in months:
    v,o=monthly[k]
    txt=f'{k} • {money(v)} nets • {n(o)} commandes'
    bars+=f'<button style="height:{v/monthly[peak][0]*100}%" aria-label="{txt}" title="{txt}"></button>'
s=f"""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Les clients qui reviennent • Axel Loukou</title><style>{css}</style>
<header><small>AXEL LOUKOU　 /　 E-COMMERCE　 /　 03</small><h1>Quels clients reviennent et quels produits achètent-ils ensemble ?</h1>Online Retail II • Royaume-Uni • 1ᵉʳ décembre 2009 au 9 décembre 2011</header>
<nav><a href="#ventes">Ventes</a><a href="#rfm">Segments</a><a href="#ret">Rétention</a><a href="#clv">Valeur à 90 jours</a><a href="#panier">Paniers</a><a href="#source">Méthode</a></nav>
<section><article><strong>{money(r['net'])}</strong>ventes nettes</article><article><strong>{n(r['orders'])}</strong>factures de vente</article><article><strong>{n(r['buyers'])}</strong>clients identifiés</article><article><strong>{pct(r['repeat']/r['buyers'])}</strong>ont acheté plusieurs fois</article></section>
<aside>Les 10 % de clients identifiés ayant le plus acheté concentrent {pct(r['top10'])} des ventes brutes identifiées. Une priorité commerciale consiste à tester une relance des {n(r['sleep'])} clients qui ont passé au moins trois commandes et n’ont plus acheté depuis 90 jours ou davantage.</aside>
<h2 id="ventes">01　Comparer des périodes complètes</h2>
<p>De janvier à novembre, les ventes nettes passent de {money(jan(2010))} en 2010 à {money(jan(2011))} en 2011, soit une variation de {pct(jan(2011)/jan(2010)-1)}. Le graphique exclut décembre 2011, limité à neuf jours. Le total général inclut cette fin de période.</p>
<output id="detail">Pic mensuel • {peak} • {money(monthly[peak][0])} nets</output><div class="chart">{bars}</div><div class="axis"><span>Déc. 2009</span><span>Déc. 2010</span><span>Nov. 2011</span></div>
<p>Sélectionnez une barre pour afficher les ventes et le nombre de factures du mois.</p>
{table('Indicateur|Montant',[[k,money(v)] for k,v in [('Ventes brutes',r['gross']),('Avoirs à déduire',r['credit']),('Ventes nettes',r['net']),('Panier moyen brut',r['gross']/r['orders']),('Dont ventes brutes sans client identifié',r['anonymous'])]])}
<p>Les avoirs représentent {pct(r['credit']/r['gross'])} du brut. Ce ratio en valeur ne mesure pas la proportion de commandes retournées. Les avoirs sont comptés au mois de leur émission.</p>
<details><summary>Huit premiers pays en ventes nettes</summary>{top('countries')}</details>
<details><summary>Huit premiers libellés de produits en ventes brutes</summary>{top('top')}</details>
<h2 id="rfm">02　Quatre profils d’acheteurs</h2>
<p>Au 10 décembre 2011, chaque client identifié est décrit par le nombre de jours depuis son dernier achat (R), le nombre de factures positives distinctes (F) et ses achats bruts cumulés (M). Le tableau donne les médianes de ces trois variables. La part des ventes se rapporte aux seules ventes brutes identifiées.</p>
{clusters}
<ul><li><b>G1 · Fidèles à forte valeur.</b> Tester un service de réapprovisionnement plutôt qu’une remise générale.</li><li><b>G2 · Anciens acheteurs réguliers.</b> Commencer par une relance des clients dont la fréquence passée était élevée.</li><li><b>G3 · Acheteurs récents.</b> Proposer des articles complémentaires lors de la prochaine visite.</li><li><b>G4 · Achats ponctuels anciens.</b> Limiter les dépenses de relance et mesurer le réachat incrémental.</li></ul>
<details><summary>Pourquoi quatre groupes ?</summary>Après transformation log(1+x) et standardisation, K-means est comparé de deux à six groupes. Deux groupes donnent la meilleure séparation selon la silhouette. Quatre groupes distinguent les anciens réguliers des clients récents tout en conservant une forte stabilité entre deux initialisations (ARI proche de 1). Ce choix est commercial. Il ne prouve pas une stabilité future.{tests}</details>
<h3>Quand qualifier un client d’inactif ?</h3>
<label>Sans achat depuis au moins <select id="days">{''.join(f'<option value="{n(v)}" {"selected" if k=="90" else ""}>{k} jours</option>' for k,v in r['inactive'].items())}</select></label>　<b id="count">{n(r['inactive']['90'])}</b> clients
<p>L’inactivité est un seuil de suivi. Un grossiste qui achète une fois par saison peut revenir après plusieurs mois.</p>
<h2 id="ret">03　Le retour après un premier achat observé</h2>
<p>Parmi les cohortes qui ont assez de recul, {pct(cohort(1))} des acheteurs reviennent le mois suivant et {pct(cohort(4))} achètent au sixième mois. Les dénominateurs diffèrent selon le recul disponible. Chaque colonne mesure l’activité pendant le mois indiqué, sans exiger d’achat les mois précédents.</p>
<details open><summary>Rétention par cohorte mensuelle</summary>{coh}</details>
<p>Plus le vert est soutenu, plus la proportion est élevée. Un tiret indique un mois non observable. Le premier achat du fichier peut être celui d’un client déjà existant, surtout en décembre 2009. Le dernier mois incomplet est exclu.</p>
<h2 id="clv">04　Combien rapportera un client à 90 jours ?</h2>
<p>La base ne renseigne ni les coûts ni la durée totale de la relation. On estime donc les ventes nettes futures à horizon fixe, une approximation partielle de la valeur client (CLV). Les caractéristiques RFM couvrent les 365 jours précédant chaque date. La forêt aléatoire apprend sur {n(tr)} clients au 1ᵉʳ mars 2011 et est évaluée sur {n(te)} clients au 1ᵉʳ septembre. Les clients sans nouvel achat restent dans le test. Le revenu futur inclut les avoirs identifiables.</p>
{table('Méthode|Erreur absolue moyenne par client',[[k,dec(v)+' £'] for k,v in [('Médiane des revenus futurs en apprentissage',med),('Achats bruts annuels × 90 / 365',naive),('Forêt aléatoire sur RFM',mae)]])}
<aside>La simple extrapolation fait mieux sur cette période. La forêt prévoit {money(pred)} contre {money(actual)} observés. Les 10 % de scores les plus élevés concentrent néanmoins {pct(cap)} du revenu du test. Il faut répéter la comparaison sur plusieurs saisons avant toute utilisation budgétaire.</aside>
<h2 id="panier">05　Quels produits proposer ensemble ?</h2>
<p>Sur {n(r['baskets'][0])} factures antérieures à septembre 2011, on recherche les paires parmi les 400 références les plus fréquentes avec au moins 100 paniers communs. Chaque référence compte une fois par facture. Les six plus forts lifts sont ensuite contrôlés sur {n(r['baskets'][1])} factures du 1ᵉʳ septembre au 9 décembre.</p>
{pairs}
<p>Le support mesure la part des paniers contenant les deux produits. La confiance est la part des paniers avec A qui contiennent aussi B. Le lift compare cette part à la fréquence générale de B. Les produits sont orientés du moins fréquent vers le plus fréquent sur la période initiale. Un lift élevé peut concerner peu de paniers.</p>
<aside>Exemple à tester sur la fiche « {html.escape(r['pairs'][0][0].strip())} » : proposer « {html.escape(r['pairs'][0][1].strip())} ». Pendant le test, {pct(r['pairs'][0][7])} des paniers avec le premier article contiennent déjà le second. Une expérience avec groupe témoin permettra de mesurer les ventes supplémentaires et la cannibalisation.</aside>
<h2 id="source">06　Du classeur au chiffre d’affaires</h2>
{table('Contrôle|Lignes',[[k,n(q[x])] for k,x in [('Deux feuilles réunies','raw'),('Sans identifiant client avant nettoyage','missing_id'),('Répétitions exactes retirées','duplicates'),('Autres lignes exclues','excluded'),('Ventes conservées','sales'),('Avoirs conservés','credits'),('Total analysé','kept'),('Dont lignes anonymes','anonymous')]])}
<p>Les deux feuilles sont rapprochées sur leurs huit colonnes. En l’absence de numéro de ligne, des lignes identiques peuvent correspondre à des achats légitimes. Leur suppression peut réduire le total. Les références retenues portent cinq chiffres suivis éventuellement de lettres. Les frais, ajustements, écritures non standard ou à prix non positif sont exclus. Les ventes ont une facture numérique et une quantité positive. Les avoirs ont un préfixe C et une quantité négative.</p>
<p>Le commerçant britannique vend des cadeaux et compte de nombreux grossistes. Les résultats décrivent son activité historique et ne représentent pas l’ensemble du marché actuel. Les ventes anonymes entrent dans les totaux et les paniers, jamais dans le suivi individuel.</p>
<footer><p>Axel Loukou • <a href="https://github.com/aayloukou/customer-retail-analytics">Code Python et notebook</a></p>Source adaptée et agrégée • Chen, D. (2012). <a href="https://doi.org/10.24432/C5CG6D">Online Retail II</a>. UCI Machine Learning Repository • <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</footer>
<script>document.querySelectorAll('.chart button').forEach(b=>['click','focus','mouseenter'].forEach(e=>b.addEventListener(e,()=>document.getElementById('detail').textContent=b.title)));document.getElementById('days').onchange=e=>document.getElementById('count').textContent=e.target.value</script></html>"""
Path('docs').mkdir(exist_ok=True)
Path('docs/index.html').write_text(s,encoding='utf-8')

from comparison import publish
publish()
