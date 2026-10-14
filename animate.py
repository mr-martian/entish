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

@dataclasses.dataclass
class Sentence:
    words: dict
    seq: list
    gloss: str = ''

    @staticmethod
    def from_csv(rows):
        print(rows)
        words = {r['id']: r for r in rows}
        seq = [r['id'] for r in rows if r['id'] != '0']
        ret = Sentence(words, seq)
        ret.gloss = words['0']['gloss']
        return ret

    def render(self, builddir, index):
        lines = []
        for wid in self.seq:
            if wid == '0':
                continue
            blob = self.words[wid]
            node_label = blob['word']
            # TODO: dictionary lookup + escaping
            if ' ' not in blob['rel']:
                lines.append(f'n{wid} [label="{node_label}"];')
            else:
                lines.append(f'n{wid} [label=<{node_label}>, {{skip{wid}}}];')
                # TODO: error checking
                a, rel, b = blob['rel'].split()
                edge_label = rel
                # TODO: dictionary lookup + escaping
                lines.append(f'n{a} -> n{b} [label=<{edge_label}>, {{skip{wid}}}];')
        graph = 'digraph {{\n' + '\n'.join(lines) + '\n}}\n'
        prefix = os.path.join(builddir, f's{index}_')
        with open(prefix + 'raw.dot', 'w') as fout:
            fout.write(graph)
        graph_args = {'skip'+w: 'style=invis' for w in self.seq}
        print(graph_args)
        for wid in self.seq:
            graph_args['skip'+wid] = ''
            fname = prefix + f'w{wid}'
            with open(fname + '.dot', 'w') as fout:
                fout.write(graph.format_map(graph_args))
            subprocess.run(['dot', fname+'.dot', '-o', fname+'.svg',
                            '-Tsvg', '-Gsize=6'], check=True)
            with open(fname+'.svg') as fin, open(fname+'.html', 'w') as fout:
                fout.write(HTML_TEMPLATE.format(
                    img=fin.read(), word_gloss=self.words[wid]['gloss'],
                    sent_gloss=self.gloss))
            subprocess.run(['chromium', '--headless',
                            '--window-size=1280,720',
                            '--force-device-scale-factor=1',
                            '--hide-scrollbars',
                            '--screenshot='+fname+'.png',
                            fname+'.html'],
                           capture_output=True)

sentences = []
with open(args.infile, newline='') as fin:
    dialect = csv.Sniffer().sniff(fin.read(1024))
    fin.seek(0)
    reader = csv.DictReader(fin, dialect=dialect)
    pieces = []
    for row in reader:
        print(row)
        if not row['id'] or row['id'] == '0':
            if pieces:
                sentences.append(Sentence.from_csv(pieces))
                pieces = []
        if row['id']:
            pieces.append(row)
    if pieces:
        sentences.append(Sentence.from_csv(pieces))

os.makedirs(args.builddir, exist_ok=True)
for i, sent in enumerate(sentences):
    sent.render(args.builddir, i)
