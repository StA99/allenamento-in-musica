// Validazione e riepilogo dell'interfaccia Figma. Nessuna scelta musicale nel browser.
const modulo = document.getElementById('allenamento');
const f = modulo.elements;
const byId = id => document.getElementById(id);
const campi = ['titolo','descrizione','data','ora','ore','minuti','distanza','battiti'];
const passi = [...modulo.querySelectorAll('[data-passo]')];
const colori = ['#ffd6bc', '#ffcbab', '#ffbe96', '#ffb083', '#ffa16e', '#ff9258', '#ff8242', '#fc702a', '#fa6016', '#fc5200'];
const scala = [
  ['Nessuno sforzo', 'Movimenti delicati e minimi. Hanno richiesto poca energia.'],
  ['Estremamente facile', 'Movimenti leggeri e senza difficoltà. Hai ancora tanta energia.'],
  ['Molto facile', 'Movimenti facili e senza sforzo. Hai prestato più attenzione alla tecnica che alla forza.'],
  ['Facile', 'Sembrava quasi un riscaldamento. Avevi abbastanza fiato per sostenere una conversazione.'],
  ['Piuttosto facile', 'Un allenamento intenso. Frequenza cardiaca elevata, ma hai ancora tanta energia.'],
  ["Un po' difficile", 'Un allenamento intenso che ti ha lasciato un po’ senza fiato e adesso senti la stanchezza.'],
  ['Difficile', 'Un allenamento faticoso che ti ha messo alla prova. Hai i muscoli in fiamme e il respiro affannoso.'],
  ['Molto difficile', 'Un allenamento intenso. Il cuore batte forte e il respiro è affannoso. Non ce la fai più.'],
  ['Estremamente duro', 'Un allenamento estremo. Respiro affannoso, muscoli provati.'],
  ['Sforzo massimo', 'Hai dato davvero il massimo. Sei senza fiato e non hai più energie.'],
];
const itNumero = new Intl.NumberFormat('it-IT', { maximumFractionDigits: 2 });
const errori = {
  titolo: 'Inserisci un titolo per l’allenamento.', descrizione: 'Aggiungi una breve descrizione.',
  data: 'Scegli la data dell’allenamento.', ora: 'Indica l’orario di inizio.',
  ore: 'Inserisci un numero intero da 0 a 999.', minuti: 'Inserisci un numero intero da 0 a 59.',
  distanza: 'Inserisci una distanza in km, anche 0.', battiti: 'Inserisci un valore intero da 1 a 250 bpm.'
};
function aggiorna(toccato) {
  if (toccato) toccato.dataset.toccato = 'true';
  const ore = Number(f.ore.value), minuti = Number(f.minuti.value);
  const durata = [ore ? ore + ' h' : '', minuti ? minuti + ' min' : ''].filter(Boolean).join(' ');
  for (const nome of campi) {
    const campo = f[nome];
    const vuoto = ['titolo','descrizione'].includes(nome) && !campo.value.trim();
    const senzaDurata = nome === 'minuti' && f.ore.validity.valid && !campo.validity.badInput && ore * 60 + minuti <= 0;
    const errore = vuoto ? errori[nome] : senzaDurata ? 'La durata deve essere di almeno un minuto.' : '';
    campo.setCustomValidity(errore);
    if (!campo.dataset.toccato) continue;
    const id = campo.id + '-error';
    let nota = byId(id);
    if (!nota) {
      nota = document.createElement('p'); nota.id = id; nota.className = 'errore-campo';
      campo.parentElement.after(nota);
    }
    const valido = campo.validity.valid;
    nota.hidden = valido; nota.textContent = valido ? '' : errore || errori[nome];
    campo.setAttribute('aria-invalid', String(!valido));
    if (valido) campo.removeAttribute('aria-describedby'); else campo.setAttribute('aria-describedby', id);
  }
  const blocchi = [campi.slice(0,2),campi.slice(2,6),campi.slice(6)].map(gruppo => gruppo.every(n => f[n].validity.valid));
  const prossimo = blocchi.indexOf(false);
  for (const [i,link] of passi.entries()) {
    link.querySelector('[data-barra]').className = 'h-1.5 w-full rounded-full transition-colors ' +
      (blocchi[i] ? 'bg-accent' : i === prossimo ? 'bg-[#ffb68f]' : 'bg-[#ededf2]');
    link.querySelector('[data-numero]').hidden = blocchi[i];
    for (const spunta of link.querySelectorAll('[data-spunta]')) spunta.toggleAttribute('hidden', !blocchi[i]);
    if (i === prossimo) link.setAttribute('aria-current','step'); else link.removeAttribute('aria-current');
  }
  const stato = blocchi.filter(Boolean).length + ' di 3 completati';
  if (byId('progresso').textContent !== stato) byId('progresso').textContent = stato;
  byId('scopri').disabled = prossimo !== -1;
  byId('submit-hint').hidden = prossimo === -1;
  if (prossimo === -1) byId('scopri').removeAttribute('aria-describedby');
  else byId('scopri').setAttribute('aria-describedby','submit-hint');
  const livello = Number(f.sforzo.value), [nome, descrizione] = scala[livello - 1];
  f.sforzo.style.setProperty('--effort',colori[livello - 1]);
  f.sforzo.setAttribute('aria-valuetext',livello + ' su 10: ' + nome);
  byId('valore-sforzo').style.backgroundColor = colori[livello - 1];
  byId('valore-sforzo').textContent = livello;
  byId('nome-sforzo').textContent = nome;
  byId('effort-description').textContent = descrizione;
  byId('riepilogo-sforzo').textContent = livello + '/10';
  byId('riepilogo-durata').textContent = f.ore.validity.valid && f.minuti.validity.valid ? durata : '—';
  byId('riepilogo-distanza').textContent = f.distanza.validity.valid && f.distanza.value ? itNumero.format(f.distanza.valueAsNumber) + ' km' : '—';
  const cuore = f.battiti.validity.valid && f.battiti.value;
  byId('riga-battiti').hidden = !cuore;
  byId('riepilogo-battiti').textContent = cuore ? Number(cuore) + ' bpm' : '';
}
modulo.addEventListener('input', () => aggiorna());
modulo.addEventListener('change', () => aggiorna());
modulo.addEventListener('focusout', event => { if (campi.includes(event.target.name)) aggiorna(event.target); });
window.addEventListener('pageshow', () => aggiorna());
aggiorna();

const vistaModulo = byId('vista-modulo');
const vistaRisultato = byId('vista-risultato');
const errore = byId('errore');

function mostraRisultato(brano, attivita, valori) {
  byId('brano-titolo').textContent = brano.titolo;
  byId('brano-artista').textContent = brano.artista;
  const jamendo = byId('jamendo');
  if (brano.url) jamendo.href = brano.url;
  else jamendo.removeAttribute('href');
  jamendo.hidden = !brano.url;
  const tema = brano.tag_in_comune.length
    ? `Il brano condivide questi temi con il racconto: ${brano.tag_in_comune.join(', ')}.`
    : 'Non ho trovato un tema in comune: ho usato lo sforzo come ripiego.';
  const atmosfera = brano.atmosfera
    ? ` Il tag «${brano.atmosfera}» è compatibile con lo sforzo di ${brano.spiegazione.sforzo}/10.` : '';
  byId('perche').textContent = tema + atmosfera;
  byId('dati-attivita').hidden = !attivita;
  byId('dati-attivita').textContent = attivita ? `Attività: ${attivita}.` : '';

  const d = brano.spiegazione;
  const contenuto = byId('dettagli-punteggio');
  contenuto.replaceChildren();
  function paragrafo(titolo, testo, classe) {
    const p = document.createElement('p');
    if (classe) p.className = classe;
    if (titolo) {
      const forte = document.createElement('strong');
      forte.textContent = titolo;
      p.append(forte);
    }
    p.append(testo);
    contenuto.append(p);
  }
  function elenco(righe) {
    const ul = document.createElement('ul');
    for (const riga of righe) {
      const li = document.createElement('li');
      li.textContent = riga;
      ul.append(li);
    }
    contenuto.append(ul);
  }
  paragrafo(`${valori.totale} punti base`, '. La scala di progetto è su 100; oggi al massimo si possono ottenere 85 punti (il ritmo non dà punti).');
  for (const [i, campo] of d.campi.entries()) {
    paragrafo(`${campo.nome}:`, campo.valutato ? ` ${valori.campi[i]} / 27,50 punti.` : ' Non valutato: nessuna parola del dizionario.');
    if (campo.righe.length) elenco(campo.righe.map(riga => `${riga.parole.join(', ')} → ${riga.tag} (${riga.presente ? 'presente' : 'assente'} nel brano).`));
  }
  if (d.solo_sforzo) paragrafo('', 'Nessun candidato con temi in comune: considero i brani con il tag dello sforzo, senza riassegnare i punti del testo.', 'note');
  paragrafo(`Sforzo ${d.sforzo}/10:`, ` ${valori.sforzo} / 30,00 punti. Il tag «${d.tag_sforzo}» è ${d.bonus ? 'presente' : 'assente'} nel brano.`);
  const ritmo = d.ritmo;
  const media = ritmo.velocita === null ? 'Per calcolare la media servono distanza e durata maggiori di zero.' : `Media: ${valori.velocita} km/h.`;
  const sport = ritmo.sport ? `Sport rilevato dal testo: ${ritmo.sport}.` : ritmo.sport_ambiguo ? 'Il testo contiene più sport.' : 'Sport non riconosciuto.';
  paragrafo('Ritmo:', ` non valutato (15 punti inattivi). ${media} ${sport} Manca un riferimento personale per lo sport; i battiti non entrano nel punteggio.`);
  const parita = d.pari === 1 ? 'non usati: nessun pari merito sul punteggio base.' : d.indizi_influenti ? `gli indizi hanno ristretto il pari merito (${d.pari} brani).` : `nessun vantaggio nello spareggio (${d.pari} brani in parità).`;
  paragrafo('Data e orario:', ` ${parita} Non danno punti.`);
  if (d.pari > 1) elenco(d.indizi.map(indizio => {
    if (!indizio.nome) return `${indizio.criterio}: non valutato, dato mancante o non valido.`;
    if (indizio.parola) return `${indizio.criterio}: ${indizio.nome} → «${indizio.parola}» nel ${indizio.fonte}.`;
    return `${indizio.criterio}: ${indizio.nome}, nessun riscontro nel titolo o nei tag.`;
  }));
  if (d.spareggio_id) paragrafo('', 'Dopo gli indizi restano più brani: vince il primo per ID, sempre nello stesso ordine.', 'note');
  paragrafo('', 'Le ripetizioni non aumentano il peso dello stesso tag all’interno di un campo. I valori a schermo sono arrotondati. Non vengono cercate parole nei testi delle canzoni.', 'note');
  byId('spiegazione').open = false;
  vistaModulo.hidden = true;
  vistaRisultato.hidden = false;
  byId('titolo-risultato').focus();
}

modulo.addEventListener('submit', async event => {
  event.preventDefault();
  if (byId('scopri').disabled) return;
  byId('scopri').disabled = true;
  errore.hidden = true;
  try {
    const dati = Object.fromEntries(new FormData(modulo));
    const risposta = await fetch('/api/consiglio', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(dati),
    });
    if (!risposta.ok) throw new Error('Non riesco a leggere la risposta del motore. Riprova.');
    const esito = await risposta.json();
    if (esito.errore) throw new Error(esito.errore);
    mostraRisultato(esito.brano, esito.attivita, esito.valori);
  } catch (problema) {
    errore.textContent = problema instanceof Error ? problema.message : 'Non riesco a trovare un brano. Riprova.';
    errore.hidden = false;
  } finally {
    aggiorna();
  }
});
byId('torna-modulo').addEventListener('click', event => {
  event.preventDefault();
  vistaRisultato.hidden = true;
  vistaModulo.hidden = false;
  byId('titolo-modulo').focus();
});
