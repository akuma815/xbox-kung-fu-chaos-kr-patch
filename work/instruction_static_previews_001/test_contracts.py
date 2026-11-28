"""Contract tests for the static diagnostic; all inputs are read-only."""
import unittest
from build_previews import load_inputs
from render_core import *

class Contracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c,cls.entries,cls.g,cls.icons,cls.tex,cls.styles,cls.guards,cls.demand=load_inputs()

    def test_exact_denominator(self):
        self.assertEqual(len(self.entries),27)
        self.assertEqual(sum(len(config_variants(e['draft_text'],self.c)) for e in self.entries),35)

    def test_exact_coverage_before_metrics(self):
        self.assertEqual(len(require_coverage([e['draft_text'] for e in self.entries],self.g)),462)
        g=dict(self.g);del g[next(iter(self.demand))]
        with self.assertRaisesRegex(ValueError,'Missing glyphs'):require_coverage([e['draft_text'] for e in self.entries],g)

    def test_missing_even_if_other_rows_fit(self):
        with self.assertRaisesRegex(ValueError,'fallback forbidden'):layout(chr(0x10ff),self.g,self.icons,{})

    def test_no_control_letters_as_glyphs(self):
        self.assertEqual(require_coverage(['\\j\\s\\n가'],self.g),{ord('가')})

    def test_unknown_control_fails(self):
        for t in ['\\q','\\','\\\\']:
            with self.assertRaises(ValueError):tokens(t)

    def test_physical_lf_is_not_authored_newline(self):
        self.assertEqual(rows('가\n가'),[['가','가']])
        self.assertEqual(rows('가\\n가'),[['가'],['가']])

    def test_terminal_blank_preserved(self):
        m=layout('가\\n',self.g,self.icons,{})
        self.assertEqual(m['authored_row_count'],2)
        self.assertTrue(m['terminal_blank_row_preserved'])
        self.assertEqual(m['height'],f32(23+23*f32(1.2)))

    def test_consecutive_blank_preserved(self):
        m=layout('가\\n\\n가',self.g,self.icons,{})
        self.assertEqual([r['blank'] for r in m['rows']],[False,True,False])
        self.assertEqual(m['items'][1]['row_1based'],3)

    def test_actual_terminal_population(self):
        actual=[e['id'].split('_VAR_')[-1] for e in self.entries if e['draft_text'].endswith('\\n')]
        self.assertEqual(actual,['LAM_2','LUCY_3','XUITAN_3'])

    def test_source_colors(self):
        self.assertEqual(self.styles[0]['text_rgba'],[130,65,65,255])
        self.assertEqual(self.styles[0]['shadow_rgba'],[34,34,34,210])
        self.assertEqual(self.styles[1]['text_rgba'],[255,255,255,255])
        self.assertEqual(self.styles[1]['shadow_rgba'],[0,0,0,255])

    def test_configs_all_retained(self):
        for e in self.entries:
            v=config_variants(e['draft_text'],self.c)
            self.assertEqual(sum(len(x['conditions']) for x in v),6)

    def test_icon_choices(self):
        for token,indices in [('a',{2}),('j',{0}),('g',{1,7}),('s',{5,9,10})]:
            self.assertEqual({v['icons']['\\'+token] for v in config_variants('\\'+token,self.c)},indices)

    def test_icon_widths(self):
        self.assertEqual({layout('\\g',self.g,self.icons,v['icons'])['width'] for v in config_variants('\\g',self.c)},{23.0})
        self.assertEqual({layout('\\s',self.g,self.icons,v['icons'])['width'] for v in config_variants('\\s',self.c)},{23.0,46.0})

    def test_odd_width_source_floor(self):
        m=layout('\\j',self.g,self.icons,{'\\j':0})
        self.assertEqual(m['rows'][0]['start_x'],308)

    def test_horizontal_overflow_fixture(self):
        m=layout('가'*38,self.g,self.icons,{})
        self.assertEqual(m['width'],684)
        self.assertTrue(m['overflow']);self.assertEqual(m['horizontal_alignment'],'LEFT')
        self.assertEqual(m['items'][35]['opacity'],f32(.4))
        self.assertEqual(m['items'][36]['opacity'],0.0)
        self.assertEqual(m['items'][37]['opacity'],0.0)
        self.assertEqual(m['authored_row_count'],1)
        self.assertEqual(m['items'][0]['width'],18)

    def test_vertical_overflow_not_auto_shrink(self):
        m=layout('\\n'.join(['가']*20),self.g,self.icons,{})
        self.assertGreater(m['height'],480)
        self.assertTrue(m['overflow']);self.assertEqual(m['horizontal_alignment'],'LEFT')
        self.assertEqual(m['authored_row_count'],20)
        self.assertEqual({q['height'] for q in m['items']},{23.0})
        self.assertTrue(all(q['opacity']==1 for q in m['items']))

    def test_demand_all_nominal_metrics(self):
        for e in self.entries:
            for v in config_variants(e['draft_text'],self.c):
                m=layout(e['draft_text'],self.g,self.icons,v['icons'])
                self.assertFalse(m['overflow'])
                self.assertEqual('\\n'.join(r['text'] for r in m['rows']),e['draft_text'])

    def test_actual_texture_extent_sampling(self):
        a=np.zeros((4,8,4),float)
        for x in range(8):a[:,x,:]=x*30
        box,s=sample_quad(a,(.25,0,.75,1),0,0,4,4)
        self.assertEqual(box,(0,0,4,4))
        self.assertEqual(s[0,0,0],60.0) # 8*.3125-.5=2, not 7*.3125-.5
        self.assertEqual(s[0,-1,0],150.0)

    def test_sampler_clamp(self):
        a=np.full((4,4,4),127.0)
        _,s=sample_quad(a,(0,0,1,1),0,0,1,1)
        self.assertTrue(np.all(s==127))

    def test_invalid_sampling_fails(self):
        for uv in [(-.1,0,1,1),(0,0,2,1),(float('nan'),0,1,1)]:
            with self.assertRaises(ValueError):sample_quad(self.tex['font'],uv,0,0,18,23)

    def test_no_silent_zero_quad(self):
        with self.assertRaises(ValueError):sample_quad(self.tex['font'],(0,0,1,1),0,0,0,23)

    def test_render_deterministic(self):
        e=self.entries[0];v=config_variants(e['draft_text'],self.c)[0]
        m=layout(e['draft_text'],self.g,self.icons,v['icons'])
        a,sa=render_scene(m,self.styles[0],self.tex);b,sb=render_scene(m,self.styles[0],self.tex)
        self.assertEqual(a.tobytes(),b.tobytes());self.assertEqual(sa,sb)

    def test_label_outside_image(self):
        e=self.entries[0];v=config_variants(e['draft_text'],self.c)[0]
        m=layout(e['draft_text'],self.g,self.icons,v['icons']);a,sa=render_scene(m,self.styles[0],self.tex)
        b=label_scene(a,'LAM_1',self.styles[0],'alt01',m,sa)
        self.assertEqual(b.crop((16,64,656,544)).tobytes(),a.tobytes())
        self.assertEqual(b.size,(672,620))

    def test_all_guards_unchanged(self):
        for p,h in self.guards.items():self.assertEqual(sha((ROOT/p).read_bytes()),h,p)

if __name__=='__main__':unittest.main(verbosity=2)
