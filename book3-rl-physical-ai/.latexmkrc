$pdf_mode = 5;
$xelatex = 'xelatex -interaction=nonstopmode -halt-on-error %O %S';
$out_dir = 'build';
ensure_path('TEXINPUTS', '../common/latex//');
