"""All source inputs read-only; unittest writes no project state."""
import unittest
from render_core import *

class Contracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=load_inputs();cls.g=cls.d['glyphs'];cls.i=cls.d['icons']
    def test_scope_and_new_font(self):
        self.assertEqual((len(self.d['instructions']),len(self.d['descriptions'])),(37,110))
        self.assertEqual(len(self.g),916)
        self.assertEqual(self.d['textures']['font'].shape,(2048,512,4))
    def test_exact_authored_text(self):
        for e in self.d['instructions']+self.d['descriptions']:
            self.assertEqual('\\n'.join(''.join(row) for row in rows(e['draft_text'])),e['draft_text'])
    def test_missing_glyphs_fail(self):
        with self.assertRaisesRegex(ValueError,'Missing glyphs'):layout(chr(0x10ff),self.g,self.i,{})
        with self.assertRaisesRegex(ValueError,'Unresolved icon'):layout('\\b',self.g,self.i,{})
    def test_unknown_control_fails(self):
        for s in ('\\','\\q','\\\\'):
            with self.assertRaises(ValueError):tokens(s)
    def test_all_source_actions(self):
        for a in self.d['prior']['action_icon_evidence']['actions']:
            variants=config_variants(a['token'],self.d['prior'])
            self.assertEqual(sum(len(v['conditions']) for v in variants),6)
            for v in variants:self.assertGreater(layout(a['token'],self.g,self.i,v['icons'])['width'],0)
    def test_blank_and_spaces(self):
        m=layout(' A \\n\\nB\\n',self.g,self.i,{})
        self.assertEqual([r['text'] for r in m['rows']],[' A ','','B',''])
        self.assertEqual(m['authored_row_count'],4);self.assertTrue(m['terminal_blank_row_preserved'])
        self.assertEqual(rows('A\nB'),[['A','B']])
    def test_floor_odd_width(self):
        m=layout('\\j',self.g,self.i,{'\\j':0});self.assertEqual(m['rows'][0]['start_x'],308.)
    def test_subtitle_scale_and_layout(self):
        cy=f32(480*f32(.82))
        for e in self.d['descriptions']:
            m=layout(e['draft_text'],self.g,self.i,{},.8,1.,(320.,cy),(0.,cy-100,640.,cy+100))
            self.assertEqual(m['height'],f32(23*f32(.8)));self.assertEqual(len(m['rows']),1)
            self.assertFalse(m['overflow']);self.assertEqual(m['metric_center'][1],cy)
    def test_control_variants_counts(self):
        self.assertEqual(sum(len(config_variants(e['draft_text'],self.d['prior'])) for e in self.d['instructions']),48)
    def test_source_styles(self):
        s=self.d['styles'];self.assertEqual(s[3]['scale'],.8);self.assertEqual(s[3]['text_rgba'],[200,200,200,255])
        self.assertEqual(s[24]['text_rgba'],[65,65,130,255]);self.assertEqual(s[25]['text_rgba'],[70,110,70,255])
    def test_horizontal_overflow_behavior(self):
        m=layout('A'*100,self.g,self.i,{})
        self.assertTrue(m['overflow']);self.assertEqual(m['horizontal_alignment'],'LEFT');self.assertEqual(len(m['rows']),1)
        self.assertEqual(m['items'][-1]['opacity'],0.)
    def test_vertical_overflow_no_shrink(self):
        m=layout('\\n'.join(['A']*20),self.g,self.i,{})
        self.assertTrue(m['overflow']);self.assertEqual({q['height'] for q in m['items']},{23.})
    def test_composition_modes(self):
        b=lambda t:{'text':t,'style':self.d['styles'][23],'geometry':layout(t,self.g,self.i,{})}
        m=compose({0:b('Winner Bonus Round'),3:b('A\\nB')})
        self.assertAlmostEqual(m['height'],23+50.6+15,places=4);self.assertEqual([b['slot'] for b in m['blocks']],[0,3])
        m=compose({3:b('A')});self.assertEqual(m['height'],23.)
        m=compose({0:b('A'),1:b('3'),2:b('A\\nB'),3:b('B\\nA')})
        self.assertAlmostEqual(m['height'],23+50.6+50.6+30,places=4)
        self.assertFalse(m['assembled_refit'])
    def test_sampler_actual_extent(self):
        a=np.zeros((4,8,4),float)
        for x in range(8):a[:,x,:]=x*30
        box,s=sample_quad(a,(.25,0,.75,1),0,0,4,4)
        self.assertEqual(s[0,0,0],60.);self.assertEqual(s[0,-1,0],150.)
    def test_positive_subpixel_quad_may_cover_no_pixel_centres(self):
        box,s=sample_quad(np.ones((4,4,4)),(0,0,1,1),.6,0,.8,1)
        self.assertEqual(box,(1,0,1,1));self.assertEqual(s.shape,(1,0,4))
    def test_labels_never_cover_scene(self):
        e=self.d['descriptions'][0];m=layout(e['draft_text'],self.g,self.i,{},.8,1.)
        im,st=render_scene(m,self.d['styles'][3],self.d['textures']);lab=label(im,'ID','subtitles','one',m,st,'conditional')
        self.assertEqual(lab.crop((40,80,680,560)).tobytes(),im.tobytes())
    def test_all_inputs_still_unchanged(self):
        for path,digest in self.d['guards'].items():self.assertEqual(sha((ROOT/path).read_bytes()),digest,path)

if __name__=='__main__':unittest.main(verbosity=2)
