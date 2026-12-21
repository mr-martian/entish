#!/bin/python3

import argparse
import csv
import dataclasses
import os
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('infile')
parser.add_argument('outfile')
parser.add_argument('--builddir', default='build')
args = parser.parse_args()

FFMPEG_DEBUG = False

HTML_TEMPLATE = '''<!doctype html>
<html>
  <head>
  </head>
  <body style="width: 1280px; height: 720px; display: grid">
    <div id="img" style="grid-column: 1">
      {img}
    </div>
    <div id="word-gloss" style="grid-column: 2">
      <p>{word_gloss}</p>
    </div>
    <div id="sent-gloss" style="grid-column: 1 / 3; text-align: center">
      <p>{sent_gloss}</p>
    </div>
  </body>
</html>
'''

WORDS = {
    'ACK': 'CA1',
    'QST': 'Rpp2',
    'AFF': 'Rmp1',
    'NULL': 'Rff1',
    'WHICH': 'CG7',
    'able': 'Rpp7 Rp1 Rf3 Rpp3 Rp9 Rf6 Rp4',
    'all': 'Rmp3 Rp4 Rpp6 Rff9 Rmp6',
    'appear': 'Rf5 Rmp4 Rff6 CE7 Rff5 Rp2',
    'attempt': 'Rff6 CG2 Rmp1 Rp6 Rmp1 Rf4 Rpp5',
    'bank': 'Rf1 Rp7 Rff3 CA1 Rff1',
    'build': 'Rpp3 Rf1 Rmp5 Rff4 Rmp1',
    'conflict': 'Rff1 Rmp6 Rp8 Rf8 Rmp9',
    'cop': 'Rf1 CF1 Rff9 Rf2 Rmp2',
    'decrease': 'Rff9 CA6 Rf3 Rff8 Rmp7 Rpp6 Rff3',
    'each': 'Rmp1 Rff3 CE5 Rff9 Rpp6',
    'effort': 'Rpp5 Rp7 Rmp4 Rff3 Rf4 Rff9',
    'emph': 'Rff9 Rp1 CF5 Rpp3 Rf2 Rff2 Rmp4',
    'five': 'Rf7 Rff8 Rpp8 Rff5 Rpp2 Rf9',
    'focus': 'CE6 Rf3 Rmp9 Rpp5 Rmp8 Rff9 Rp9',
    'fog': 'Rf8 CD8 Rpp2 Rp6 Rf2 Rp3 Rpp8',
    'force': 'Rmp3 Rff9 CB1 Rff8 Rp7',
    'germinate': 'Rp1 Rmp2 Rpp3 CB8 Rp2 Rff7 Rp7',
    'hear': 'Rp6 Rf7 Rpp4 Rff5 Rf7 Rff5',
    'holiday': 'Rff9 Rpp6 Rp3 Rmp1 Rf7',
    'idea': 'Rpp9 Rff7 Rpp7 Rmp7 Rff9 Rmp5',
    'knotted': 'Rff9 Rf5 Rmp5 Rf4 Rp6',
    'knowledge': 'Rf8 Rp9 CD1 Rf1 Rp8 Rpp9',
    'land': 'Rpp7 Rp1 Rff5 Rf5 Rmp5',
    'learn': 'Rpp7 Rff8 Rf2 Rpp4 Rmp2',
    'less': 'Rff2 Rp3 Rf2 Rp6 Rmp4 Rff2 Rpp8',
    'max': 'Rmp3 Rff3 Rp9 Rpp7 Rf5 Rmp6',
    'new': 'Rff7 Rf6 Rmp3 Rf1 Rmp3',
    'one': 'Rp5 Rff5 Rpp4 Rmp5 Rp8 CB9',
    'other-side': 'Rp1 Rff6 Rmp6 CA1 Rff5 Rmp8 Rp9',
    'panoply': 'Rmp6 Rff6 Rpp7 Rff3 Rmp2 Rp1',
    'pron': 'Rff5 Rmp6 Rpp7 Rmp1 Rpp1',
    'quantity': 'Rmp4 Rpp7 Rp8 Rf7 Rpp7 Rf3 Rff8',
    'reality': 'Rpp9 Rmp8 Rf6 Rp7 CA6 Rp7',
    'ref': 'Rp6 Rmp2 Rf6 Rmp3 Rff9 CE1',
    'remainder': 'Rff1 Rp4 Rmp8 Rf5 Rp7 Rmp8',
    'river': 'Rp5 Rff9 CG1 Rp7 Rff6',
    'root': 'Rmp6 Rpp7 Rff4 Rmp5 Rff7 CG9 Rff3',
    'sea': 'Rpp3 Rmp4 Rpp2 Rmp1 Rpp1',
    'selection': 'Rp8 Rf2 Rpp7 Rmp9 Rf1',
    'source': 'CD6 Rpp8 Rff2 Rmp4 Rpp5',
    'speaker': 'CD8 Rp2 Rf6 Rff4 Rmp2 Rp8 Rmp3',
    'strange': 'Rff6 Rp8 Rmp6 Rpp3 Rff2',
    'uncertain': 'Rp1 Rff7 Rpp6 Rff6 Rp7 Rf2',
    'understand': 'Rmp9 Rf6 Rff8 Rp4 Rf9 Rpp8 Rmp7',
    'west': 'CF5 Rmp6 Rpp9 Rf4 Rff9 Rp2 Rf8',
    'word': 'Rpp6 Rp5 Rpp9 Rmp9 Rpp9 Rmp1 Rff5',
    'zero': 'Rpp1 Rmp5 Rp9 Rf7 Rff2 Rmp1 Rf4',
    'agt': 'Rp7',
    'cause-by': 'Rpp8',
    'cmpl': 'Rf5',
    'compare': 'Rmp3',
    'conj': 'Rpp9',
    'desc': 'Rf8',
    'exp': 'Rff1',
    'inv-agt': 'Rff2 Rp7',
    'inv-loc': 'Rff2 Rpp1',
    'inv-thm': 'Rff2 Rmp1',
    'loc': 'Rpp1',
    'manner': 'Rpp2',
    'poss': 'Rmp7',
    'quant': 'Rmp9',
    'thm': 'Rmp1',
}

@dataclasses.dataclass
class Sentence:
    words: dict
    seq: list
    gloss: str = ''

    @staticmethod
    def from_csv(rows):
        words = {r['id']: r for r in rows}
        seq = [r['id'] for r in rows if r['id'] != '0']
        ret = Sentence(words, seq)
        ret.gloss = words['0']['gloss']
        return ret

    def make_audio(self, path, speaker, phonemes, slide, silence=1):
        ls = []
        ph = phonemes.split()
        for p in ph:
            ls += ['-i', f'phonemes/{speaker}_{p}.wav']
        for i in range(silence):
            ls += ['-i', 'phonemes/gap.wav']
        n = len(ph) + silence
        acf = []
        for i in range(1, n):
            fin = f'a{i-1}' if i > 1 else '1:a'
            fout = 'out' if i+1 == n else f'a{i}'
            acf.append(f'[{fin}][{i}:a]acrossfade=d=0.3[{fout}]')
        cmd = ['ffmpeg', '-y', '-loglevel', 'warning',
               '-loop', '1', '-i', slide,
               *ls,
               '-filter_complex', ';'.join(acf),
               '-map', '[out]',
               '-map', '0:v',
               #'-vf', 'scale=w=1280:h=720',
               '-shortest',
               '-c:v', 'libx264', '-tune', 'stillimage',
               '-pix_fmt', 'yuv420p',
               path]
        if FFMPEG_DEBUG:
            print(cmd)
        subprocess.run(cmd, capture_output=(not FFMPEG_DEBUG))

    def render(self, builddir, index):
        print('Sentence', index)
        lines = []
        initial = {'ACK': 'style=invis'}
        update = {}
        prev_words = {}
        steps = []
        for wid in self.seq:
            if wid == '0':
                continue
            print('\tWord', wid)
            gloss = self.words[wid]['gloss']
            blob = self.words[wid]
            node_label = blob['word']
            word = ''
            prev_words[wid] = ''
            if node_label not in WORDS:
                print('unknown word:', node_label)
            else:
                word = WORDS[node_label]
                node_label = f'{word}<BR/><FONT FACE="courier new">{node_label}</FONT>'
            lines.append(f'n{wid} [label=<{node_label}>, {{node{wid}}}];')
            initial['node'+wid] = 'style=invis'
            if wid == '1':
                initial['node'+wid] = ''
            update['node'+wid] = ''
            if ' ' in blob['rel']:
                guesses = blob['guesses'].replace(',', '').split()
                a, rel, b = blob['rel'].split()
                edge_label = rel
                if edge_label not in WORDS:
                    print('unknown relation:', edge_label)
                rel_word = WORDS.get(edge_label, '')
                edge_label = f'{rel_word}<BR/><FONT FACE="courier new">{edge_label}</FONT>'
                lines.append(f'n{a} -> n{b} [label=<{edge_label}>, {{edge_{a}_{b}}}];')
                initial[f'edge_{a}_{b}'] = 'style=invis'
                update[f'edge_{a}_{b}'] = 'style=dotted'
                utter = word
                if a == wid:
                    utter += ' ' + rel_word
                else:
                    utter = rel_word + ' ' + utter
                steps.append((update.copy(), utter, 1, gloss))
                update = {}
                for g in guesses:
                    ga = a if a == wid else g
                    gb = b if b == wid else g
                    if ga != a or gb != b:
                        lines.append(f'n{ga} -> n{gb} [label=<{edge_label}>, {{edge_{ga}_{gb}}}];')
                    initial[f'edge_{ga}_{gb}'] = 'style=invis'
                    update[f'edge_{ga}_{gb}'] = 'style=dashed'
                    pword = prev_words[ga if gb == wid else gb]
                    steps.append((update.copy(), pword + ' ' + WORDS['QST'], 2, gloss))
                    update = {f'edge_{ga}_{gb}': 'style=invis'}
                update[f'edge_{a}_{b}'] = 'style=bold'
                steps.append((update.copy(), WORDS['AFF'], 1, gloss))
                update = {f'edge_{a}_{b}': ''}
            else:
                steps.append((update.copy(), word, 1, gloss))
                steps.append(({'ACK': ''}, WORDS['ACK'], 2, gloss))
                update = {'ACK': 'style=invis'}
        lines.append(f'ACK [label=<{WORDS["ACK"]}<BR/><FONT FACE="courier new">ACK</FONT>>, {{ACK}}];')
        graph = 'digraph {{\n' + '\n'.join(lines) + '\n}}\n'
        prefix = os.path.join(builddir, f's{index}_')
        with open(prefix + 'raw.dot', 'w') as fout:
            fout.write(graph)
        graph_args = initial.copy()
        for idx, (update, utter, speaker, gloss) in enumerate(steps):
            graph_args.update(update)
            fname = prefix + str(idx)
            print('\tClip', idx)
            with open(fname + '.dot', 'w') as fout:
                fout.write(graph.format_map(graph_args))
            subprocess.run(['dot', fname+'.dot', '-o', fname+'.svg',
                            '-Tsvg', '-Gsize=6'], check=True)
            with open(fname+'.svg') as fin, open(fname+'.html', 'w') as fout:
                fout.write(HTML_TEMPLATE.format(
                    img=fin.read(), word_gloss=gloss,
                    sent_gloss=self.gloss))
            subprocess.run(['chromium', '--headless',
                            '--window-size=1280,720',
                            '--force-device-scale-factor=1',
                            '--hide-scrollbars',
                            '--screenshot='+fname+'.png',
                            fname+'.html'],
                           capture_output=True)
            self.make_audio(
                fname+'.mp4',
                speaker,
                utter,
                fname+'.png',
                silence=(1 if idx+1 < len(steps) else 3),
            )
            yield fname+'.mp4'

sentences = []
with open(args.infile, newline='') as fin:
    dialect = csv.Sniffer().sniff(fin.read(1024))
    fin.seek(0)
    reader = csv.DictReader(fin, dialect=dialect)
    pieces = []
    for row in reader:
        if not row['id'] or row['id'] == '0':
            if pieces:
                sentences.append(Sentence.from_csv(pieces))
                pieces = []
        if row['id']:
            pieces.append(row)
    if pieces:
        sentences.append(Sentence.from_csv(pieces))

os.makedirs(args.builddir, exist_ok=True)
fragments = []
for i, sent in enumerate(sentences):
    fragments += list(sent.render(args.builddir, i))
#cmd = ['ffmpeg', '-y', '-loglevel', 'warning']
#fc = []
#for i, v in enumerate(fragments):
#    cmd += ['-i', v]
#    fc += [f'[{i}:v]', f'[{i}:a]']
#cmd += ['-filter_complex',
#        ' '.join(fc) + f' concat=n={len(fragments)}:v=1:a=1 [v] [a]',
#        '-map', '[v]', '-map', '[a]', args.outfile]
path = os.path.join(args.builddir, 'clips.txt')
with open(path, 'w') as fout:
    fout.write('\n'.join(f'file {os.path.basename(f)}' for f in fragments))
cmd = ['ffmpeg', '-y', '-loglevel', 'warning',
       '-f', 'concat', '-i', path, '-c', 'copy', args.outfile]
print('Concatenating', len(fragments), 'clips...')
if FFMPEG_DEBUG:
    print(' '.join(cmd))
subprocess.run(cmd, capture_output=(not FFMPEG_DEBUG))
