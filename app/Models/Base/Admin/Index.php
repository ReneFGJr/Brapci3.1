<?php

namespace App\Models\Base\Admin;

use CodeIgniter\Model;

class Index extends Model
{
    protected $DBGroup          = 'default';
    protected $table            = 'indices';
    protected $primaryKey       = 'id';
    protected $useAutoIncrement = true;
    protected $insertID         = 0;
    protected $returnType       = 'array';
    protected $useSoftDeletes   = false;
    protected $protectFields    = true;
    protected $allowedFields        = [];

    // Dates
    protected $useTimestamps = false;
    protected $dateFormat    = 'datetime';
    protected $createdField  = 'created_at';
    protected $updatedField  = 'updated_at';
    protected $deletedField  = 'deleted_at';

    // Validation
    protected $validationRules      = [];
    protected $validationMessages   = [];
    protected $skipValidation       = false;
    protected $cleanValidationRules = true;

    // Callbacks
    protected $allowCallbacks = true;
    protected $beforeInsert   = [];
    protected $afterInsert    = [];
    protected $beforeUpdate   = [];
    protected $afterUpdate    = [];
    protected $beforeFind     = [];
    protected $afterFind      = [];
    protected $beforeDelete   = [];
    protected $afterDelete    = [];

    function index($act = '', $subact = '', $id ='', $id2 ='', $id3 = '')
    {
        $sx = '';
        $sx .h($act.' '.$subact);
        switch ($act) {
            case 'AI':
                $NLP = new \App\Models\AI\NLP\Index();
                $sx .= $NLP->index($subact,$id,$id2);
                break;
            case 'asc':
                $RDFliteral = new \App\Models\RDF2\RDFliteral();
                $sx .= $RDFliteral->ascii();
                break;
            case 'sitemap':
                $SiteMap = new \App\Models\Sitemap\Index();
                $sx .= $SiteMap->index($subact,$id,$id2);
                break;
            case 'pdf':
                $sx .= $this->pdf($subact, $id, $id2, $id3);
                break;
            case 'literal':
                $sx .= $this->literal($subact, $id, $id2, $id3);
                break;
            case 'alias':
                $sx .= $this->alias($subact,$id,$id2,$id3);
                break;
            case 'alias_rdf':
                $sx .= $this->alias_rdf($subact, $id, $id2, $id3);
                break;
            case 'person':
                $sx .= h("Ponto de acesso - Pessoas");
                $Authors = new \App\Models\Base\Authors();
                $sx .= $Authors->form_search();
                $sx .= $Authors->search(get('text'));
                $sx = bs(bsc($sx));
                break;
            case 'corporatebody':
                $sx .= h("Ponto de acesso - Instituições");
                $CorporateBody = new \App\Models\Base\Corporatebody();
                $sx .= $CorporateBody->form_search();
                $sx .= $CorporateBody->search(get('text'));
                $sx = bs(bsc($sx));
                break;
            case 'section':
                $sx .= h("Sections");
                $section = new \App\Models\Base\Sections();
                $sx .= $section->list_not_group();
                $sx .= $section->create_sections();
                break;
            case 'page':
                $WP = new \App\Models\WP\Index();
                $sx .= $WP->index($subact, $id, $id2, $id3);
                break;
            case 'book':
                $Book = new \App\Models\Books\Index();
                $sx .= $Book->index($subact,$id,$id2,$id3);
                break;
            case 'mysql':
                $Mysql = new \App\Models\Io\Mysql();
                $sx .= $Mysql->index($subact,$id,$id2,$id3);
                break;
            case 'task_clear':
                $BOTS = new \App\Models\Bots\Index();

                $BOTS->task_remove($subact);
                $sx .= 'Remove '. $subact;
                $sx .= wclose();
                break;
            case 'issue':
                $sx .= $this->issue($subact,$id,$id2,$id3);
                break;
            case 'problems':
                $Elastic = new \App\Models\ElasticSearch\Index();
                $sx .= $Elastic->index($act, $subact, $id, $id2, $id3);
                break;
            case 'find':
                $Find = new \App\Models\Find\Books\Db\Find();
                $sx .= $Find->index($subact, $id, $id2, $id3);
                break;
            case 'vc':
                $Thesaurus = new \App\Models\ControlledVocabulary\Thesaurus();
                $sx .= $Thesaurus->index($subact, $id, $id2, $id3);
                break;
            case 'cron':
                $Cron = new \App\Models\Bots\Cron();
                $sx .= $Cron->index($subact,$id,$id2,$id3);
                break;
            case 'dataset':
                $API = new \App\Models\ElasticSearch\Index();
                $sx .= $API->show_error($subact,$id,$id2,$id3);
                break;
            case 'elastic':
                $API = new \App\Models\ElasticSearch\Index();
                $sx .= bs(bsc($API->index('update_index'),12));
                break;
            case 'reports':
                $Reports = new \App\Models\Base\Admin\Reports();
                $sx .= $Reports->index($subact,$id,$id2,$id3);
                break;
            case 'cache':
                $Cache = new \App\Models\Functions\Cache();
                $sx = $Cache->index();
                break;
            case 'lattes':
                $Lattes = new \App\Models\Api\Lattes\Index();
                $sx .= $Lattes->index($subact, $id, $id2);
                break;
            case 'bugs':
                $Bugs = new \App\Models\Functions\Bugs();
                $sx = $Bugs->index($subact, $id, $id2, $id3);
                break;
            case 'manegement':
                $Manegement = new \App\Models\Base\Manegement();
                $sx = $Manegement->index($subact, $id, $id2, $id3);
                break;
            case 'export':
                $Export = new \App\Models\Base\Export();
                $sx = $Export->index($subact, $id, $id2, $id3);
                break;
            case 'qualis':
                $Qualis = new \App\Models\Qualis\Index();
                $sx = $Qualis->index($subact,$id,$id2,$id3);
                break;
            case 'oauth2':
                $Oauth2 = new \App\Models\Oauth2\Index();
                $sx = $Oauth2->OAUTH2();
                break;
            case 'events':
                $Event = new \App\Models\Functions\Event();
                $sx .= $Event->index($subact, $id);
                break;
            case 'email':
                $Email = new \App\Models\Functions\Email();
                $sx .= $Email->test();
                break;
            case 'socials':
                $Socials = new \App\Models\Socials();
                $sx .= $Socials->index($subact, $id);
                break;
            case 'source':
                $Sources = new \App\Models\Base\Sources();
                $sx .= $Sources->index($subact, $id, $id2, $id3);
                break;
            default:

                if (isset($_SESSION['id'])) {
                    $Socials = new \App\Models\Socials();
                    $BUGS = new \App\Models\Functions\Bugs();

                    $Manegement = new \App\Models\Base\Manegement();
                    $sx = $Manegement->index($subact, $id, $id2, $id3);

                    $user_id = $_SESSION['id'];
                    $usd = $Socials->find($user_id);
                    $user_name = $usd['us_nome'];
                    $sx .= bs(bsc(h(lang('brapci.Hello') . ' ' . $user_name . ' !', 2),12));
                    $sb = h('Painel',3);

                    $sa = '';
                            $img_mysql = '<img src="'.PATH.'/img/icons/mysql.svg" height="40">';
                            $img_elastic = '<img src="'.PATH.'/img/icons/elasticsearch.png" height="40">';
                            $img_page = '<img src="' . PATH . '/img/icons/ckedit.png" height="40">';
                            $img_sitemap = '<img src="' . PATH . '/img/icons/sitemap.png" height="40">';
                            $sa .= $this->benancib_admin();
                            $sa .= $this->menu();
                            $sb .= '<a title="Bots" href="'.PATH.'/bots/" class="text-success me-2">'.bsicone('android',32).'</a>';
                            $sb .= '<a title="Export" href="' . PATH . 'bots/export/" class="text-success me-2">' . bsicone('upload', 32) . '</a>';
                            $sb .= '<a title="Cron" href="'.PATH.'/admin/cron/" class="text-success me-2">'.bsicone('clock-1',32).'</a>';
                            $sb .= '<a title="Bugs" href="' . PATH . '/admin/bugs/" class="text-success me-2">' . bsicone('bug', 32) . '</a>';
                            $sb .= '<a title="Problems in Export File" href="' . PATH . '/admin/problems/" class="text-success me-2">' . bsicone('maid', 32) . '</a>';
                            $sb .= '<a title="MySQL" href="' . PATH . '/admin/mysql/" class="text-success me-2">' . $img_mysql . '</a>';
                            $sb .= '<a title="ElasticSearch" href="' . PATH . '/elasticsearch/" class="text-success me-2">' . $img_elastic . '</a>';
                            $sb .= '<a title="Content Page" href="' . PATH . '/admin/page/" class="text-success me-2">' . $img_page . '</a>';
                            $sb .= '<a title="SiteMap" href="' . PATH . '/admin/sitemap/" class="text-success me-2">' . $img_sitemap . '</a>';
                            $sb .= $BUGS->resume();
                            $sb .= $this->reports();

                    $sx .= bs(bsc($sa, 6). bsc($sb, 6));
                }
        }
        return $sx;
    }

    function literal($id)
        {
            $sx = '';
            $RDF = new \App\Models\RDF2\RDF();
            $dt = $RDF->le($id);

            if (get("action") != '') {

                $RDFliteral = new \App\Models\RDF2\RDFliteral();
                $dd = [];
                $dd['n_name'] = get("n_name");
                $idn = $dt['concept']['id_n'];
                $RDFliteral->set($dd)
                        ->where('id_n', $idn)
                        ->update();
                $sx = metarefresh(PATH.'admin/alias/'.$id);
                return $sx;
            }

            if ($dt != '')
                {
                    $sx = form_open();
                    $sx .= form_input('n_name',$dt['concept']['n_name'],['class'=>'full']);
                    $sx .= form_submit('action','SAVE');
                    $sx .= form_close();
                }
            return bs(bsc($sx));
        }

    function alias($d1, $idx, $d3, $d4)
    {
        $RDF = new \App\Models\RDF2\RDF();
        $RDFclass = new \App\Models\RDF2\RDFclass();
        $RDFconcept = new \App\Models\RDF2\RDFconcept();

        $t = $RDF->le($d1);
        $class = $t['concept']['c_class'];

        $idc = $RDFclass->getClass($class);

        /***************** Change Class */
        if ($idx == 'change') {
            $idc = $RDFclass->getClass($d3);
            $dd = [];
            $dd['cc_class'] = $idc;
            $RDFconcept->set($dd)->where('id_cc', $d1)->update();
            $idx = 0;
        }

        if (isset($_POST['ids'])) {
            $ids = $_POST['ids'];
            foreach ($ids as $i => $idz) {
                $dd['cc_use'] = $d1;
                $RDFconcept->set($dd)->where('id_cc', $idz)->update();
            }
        }


        $sx = '';
        $dt = $RDF->le($d1);
        $name = $dt['concept']['n_name'];
        $sx .= h($name, 2);
        $sx .= $dt['concept']['c_class'];
        $sx .= '<hr>';
        switch ($dt['concept']['c_class']) {
            case 'Person':
                $sx .= '<a href="' . PATH . 'admin/person">Voltar</a>';
                break;
            case 'CorporateBody':
                $sx .= '<a href="' . PATH . 'admin/corporatebody">Voltar</a>';
                break;
        }

        $sx .= ' | ';
        $sx .= '<a class="btn-danger ms-5" href="' . PATH . 'admin/literal/' . $d1 . '">Editar Literal</a>';
        $sx .= ' | ';
        $sx .= '<a class="btn-danger ms-5" href="' . PATH . 'admin/alias/' . $d1 . '/change/CorporateBody">Mudar Classe [Corporate Body]</a>';
        $sx .= '<hr>';

        $txt = explode(' ', $name);

        $i = 0;
        $sxa = '';
        foreach ($txt as $l) {
            $link = '<a href="' . PATH . 'admin/alias/' . $d1 . '/' . $i . '">';
            $linka = '</a>';
            $sx .= $link . $l . $linka . ' ';
            $i++;
        }
        if ($idx == '') {
            $idx = 0;
        }

        $dt = $RDFconcept
            ->join('brapci_rdf.rdf_literal', 'id_n = cc_pref_term')
            ->like('n_name', $txt[$idx])
            ->where('cc_class', $idc)
            ->where('cc_use = id_cc')
            ->where('id_cc <> ' . $d1)
            ->orderBy('n_name')
            ->findAll(1000);

        foreach ($dt as &$line) {
            $line['similarity'] = $this->aliasSimilarity($name, $line['n_name']);
        }
        unset($line);
        usort($dt, static function ($left, $right) {
            return ($right['similarity'] <=> $left['similarity'])
                ?: strcmp($left['n_name'], $right['n_name'])
                ?: ($left['id_cc'] <=> $right['id_cc']);
        });

        $sa = form_open();
        $sb = '';
        foreach ($dt as $line) {
            $similarity = $line['similarity'];
            $color = $similarity == 100 ? '#0d6efd' : ($similarity >= 90 ? '#198754' : '#6c757d');
            // Truncate so a near match is never displayed as 100%.
            $percent = number_format(floor($similarity * 10) / 10, 1, ',', '');
            $nn = htmlspecialchars($line['n_name'], ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
            $sa .= '<label style="color: ' . $color . '">'
                . form_checkbox('ids[]', $line['id_cc']) . ' ' . $nn
                . ' <span>(' . $percent . '%)</span></label><br>';
        }

        $sa .= form_submit('action', 'Join');
        $sa .= form_close();
        $sx = bsc($sx, 12);
        $sx .= bsc($sa, 6);
        $sx .= bsc($sb, 6);
        $sx = bs($sx);
        return $sx;
    }

    private function aliasSimilarity(string $reference, string $candidate): float
    {
        $normalize = static function (string $name): array {
            $name = mb_strtolower($name, 'UTF-8');
            $name = trim(preg_replace('/\s+/u', ' ', $name));
            return preg_split('//u', $name, -1, PREG_SPLIT_NO_EMPTY);
        };
        $left = $normalize($reference);
        $right = $normalize($candidate);
        $length = max(count($left), count($right));
        if ($length === 0 || $left === $right) {
            return 100.0;
        }

        // Levenshtein over Unicode characters, rather than UTF-8 bytes.
        $previous = range(0, count($right));
        foreach ($left as $i => $character) {
            $current = [$i + 1];
            foreach ($right as $j => $other) {
                $current[$j + 1] = min(
                    $current[$j] + 1,
                    $previous[$j + 1] + 1,
                    $previous[$j] + ($character === $other ? 0 : 1)
                );
            }
            $previous = $current;
        }
        return 100.0 * (1 - $previous[count($right)] / $length);
    }

    function alias_rdf($d1,$idx,$d3,$d4)
        {
            $RDF = new \App\Models\RDF2\RDF();
            $RDFclass = new \App\Models\RDF2\RDFclass();
            $RDFconcept = new \App\Models\RDF2\RDFconcept();

            $t = $RDF->le($d1);
            $class = $idx;

            $idc = $idx;

            if (isset($_POST['ids']))
                {
                    $ids = $_POST['ids'];
                    foreach($ids as $i=>$idz)
                        {
                            $dd['cc_use'] = $d1;
                            $RDFconcept->set($dd)->where('id_cc',$idz)->update();
                        }
                }


            $sx = '';

            /******************************* FILTRO */
            $sx .= form_open();
            $sx .= 'Filtro: ';
            $sx .= form_input('filter','',get("filter"));
            $sx .= form_submit('action', 'Filter');
            $sx .= form_close();
            $dt = $RDF->le($d1);
            $name = $dt['concept']['n_name'];
            $sx .= h($name,2);
            $sx .= $dt['concept']['c_class'];
            $sx .= '<hr>';

            $sx .= '<a href="' . PATH . 'admin/">Voltar</a>';

            $sx .= ' | ';
            $sx .= '<a class="btn-danger ms-5" href="' . PATH . 'admin/literal/' . $d1 .'">Editar Literal</a>';
            $sx .= '<hr>';

            $txt = explode(' ',$name);

            $i = 0;
            $sxa = '';
            foreach($txt as $l)
                {
                    $link = '<a href="'.PATH.'admin/alias/'.$d1.'/'.$i.'">';
                    $linka = '</a>';
                    $sx .= $link.$l.$linka.' ';
                    $i++;
                }
            if ($idx == '')
                {
                    $idx = 0;
                }

            $dt = $RDFconcept
                ->join('brapci_rdf.rdf_literal', 'id_n = cc_pref_term')
                ->like('n_name', get("filter"))
                ->where('cc_class', $idc)
                ->where('cc_use = id_cc')
                ->where('id_cc <> '.$d1)
                ->orderBy('n_name')
                ->findAll(1000);

            $sa = form_open();
            $sb = '';
            foreach($dt as $id=>$line)
                {
                    $nn = $line['n_name'];
                    foreach($txt as $l)
                        {
                            $nn = troca($nn,$l,'<b>'.$l.'</b>');
                        }
                    $sa .= form_checkbox('ids[]', $line['id_cc']) . ' ' . $nn . '<br>';
                }

            $sa .= form_submit('action','Join');
            $sa .= form_close();
            $sx = bsc($sx,12);
            $sx .= bsc($sa,6);
            $sx .= bsc($sb, 6);
            $sx = bs($sx);
            return $sx;
        }

    function issue($d1,$d2,$d3)
        {
            $ISSUE = new \App\Models\Base\Issues();
            switch($d1)
                {
                    case 'edit':
                        if ((int)$d2 === 0 && (int)get('source') > 0) {
                            $_POST['is_source'] = (int)get('source');
                        }
                        return $ISSUE->edit((int)$d2);

                    case 'works':
                        return $this->issueWorksPage($ISSUE, (int)$d2);

                    case 'check':
                        $sa = bsc($this->issueHeader('Verificar classes dos fascículos'),12);
                        $sa .= $ISSUE->check_issues();
                        return bs($sa);
                    break;

                    case 'check2':
                        $sa = bsc($this->issueHeader('Verificar anos dos fascículos'), 12);
                        $sa .= $ISSUE->check_issues_year();
                        return bs($sa);
                        break;

                    case 'check3':
                        $sa = bsc($this->issueHeader('Verificar tipos de eventos'), 12);
                        $sa .= $ISSUE->check_issues_type();
                        return bs($sa);
                        break;

                    default:
                        return $this->issueDashboard($ISSUE);
                        break;
                }
        }

    private function issueHeader($title)
        {
            $sx = '<div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-4">';
            $sx .= '<div><div class="text-uppercase small text-secondary fw-semibold">Administração</div>';
            $sx .= '<h2 class="mb-0">'.htmlspecialchars($title, ENT_QUOTES, 'UTF-8').'</h2></div>';
            $sx .= '<a class="btn btn-outline-secondary" href="'.PATH.'admin/issue">'.bsicone('arrow-left').' Voltar</a>';
            $sx .= '</div>';
            return $sx;
        }

    private function issueDashboard($ISSUE)
        {
            $Sources = new \App\Models\Base\Sources();
            $sourceId = (int)get('source');
            $sources = $Sources
                ->select('id_jnl, jnl_name, jnl_name_abrev, jnl_collection, jnl_issn, jnl_eissn, jnl_active')
                ->whereIn('jnl_collection', ['JA', 'JE', 'EV'])
                ->orderBy('jnl_collection', 'ASC')
                ->orderBy('jnl_name', 'ASC')
                ->findAll();

            $selected = null;
            foreach ($sources as $source) {
                if ((int)$source['id_jnl'] === $sourceId) {
                    $selected = $source;
                    break;
                }
            }

            $sx = '<div class="container py-4">';
            $sx .= '<div class="row g-4 align-items-stretch mb-4">';
            $sx .= '<div class="col-lg-8"><div class="card border-0 shadow-sm h-100"><div class="card-body p-4">';
            $sx .= '<div class="text-uppercase small text-primary fw-semibold mb-1">Gestão do acervo</div>';
            $sx .= '<h1 class="h3 mb-2">Fascículos de periódicos e eventos</h1>';
            $sx .= '<p class="text-secondary mb-4">Selecione uma fonte para consultar, criar ou editar seus fascículos.</p>';
            $sx .= '<form method="get" action="'.PATH.'admin/issue">';
            $sx .= '<label for="issue-source" class="form-label fw-semibold">Periódico / evento</label>';
            $sx .= '<div class="input-group input-group-lg"><span class="input-group-text">'.bsicone('search').'</span>';
            $sx .= '<select class="form-select" id="issue-source" name="source" required onchange="this.form.submit()">';
            $sx .= '<option value="">Selecione uma fonte...</option>';
            $groups = ['JA' => 'Periódicos brasileiros', 'JE' => 'Periódicos estrangeiros', 'EV' => 'Eventos'];
            foreach ($groups as $code => $label) {
                $sx .= '<optgroup label="'.$label.'">';
                foreach ($sources as $source) {
                    if ($source['jnl_collection'] !== $code) continue;
                    $name = trim($source['jnl_name_abrev'].' — '.$source['jnl_name'], ' —');
                    $sel = (int)$source['id_jnl'] === $sourceId ? ' selected' : '';
                    $sx .= '<option value="'.(int)$source['id_jnl'].'"'.$sel.'>'.htmlspecialchars($name, ENT_QUOTES, 'UTF-8').'</option>';
                }
                $sx .= '</optgroup>';
            }
            $sx .= '</select><button class="btn btn-primary" type="submit">Abrir</button></div></form>';
            $sx .= '</div></div></div>';

            $sx .= '<div class="col-lg-4"><div class="card border-0 bg-light h-100"><div class="card-body p-4">';
            $sx .= '<h2 class="h6 text-uppercase text-secondary">Ferramentas de consistência</h2>';
            $sx .= '<div class="d-grid gap-2 mt-3">';
            $sx .= '<a class="btn btn-outline-secondary text-start" href="'.PATH.'admin/issue/check">Verificar classes</a>';
            $sx .= '<a class="btn btn-outline-secondary text-start" href="'.PATH.'admin/issue/check2">Verificar anos</a>';
            $sx .= '<a class="btn btn-outline-secondary text-start" href="'.PATH.'admin/issue/check3">Verificar tipos de eventos</a>';
            $sx .= '</div></div></div></div></div>';

            if ($sourceId > 0 && $selected === null) {
                $sx .= '<div class="alert alert-warning">O periódico ou evento selecionado não foi encontrado.</div>';
            }

            if ($selected !== null) {
                $issues = $ISSUE->where('is_source', $sourceId)
                    ->orderBy('is_source_issue_use IS NOT NULL', 'ASC', false)
                    ->orderBy('is_year', 'DESC')->orderBy('is_vol', 'DESC')->orderBy('is_nr', 'DESC')->findAll();
                $type = $selected['jnl_collection'] === 'EV' ? 'Evento' : 'Periódico';
                $identifier = trim((string)($selected['jnl_issn'] ?: $selected['jnl_eissn']));
                $sx .= '<div class="card border-0 shadow-sm"><div class="card-header bg-white p-4 border-bottom">';
                $sx .= '<div class="d-flex flex-wrap justify-content-between align-items-start gap-3"><div>';
                $sx .= '<span class="badge bg-primary-subtle text-primary mb-2">'.$type.'</span>';
                $sx .= '<h2 class="h4 mb-1">'.htmlspecialchars($selected['jnl_name'], ENT_QUOTES, 'UTF-8').'</h2>';
                $sx .= '<div class="text-secondary">'.htmlspecialchars($selected['jnl_name_abrev'], ENT_QUOTES, 'UTF-8');
                if ($identifier !== '') $sx .= ' · ISSN '.htmlspecialchars($identifier, ENT_QUOTES, 'UTF-8');
                $sx .= ' · '.count($issues).' fascículo(s)</div></div>';
                $sx .= '<a class="btn btn-primary" href="'.PATH.'admin/issue/edit/0?source='.$sourceId.'">'.bsicone('plus').' Novo fascículo</a>';
                $sx .= '</div></div><div class="card-body p-0">';

                if (count($issues) === 0) {
                    $sx .= '<div class="text-center text-secondary p-5"><div class="h5">Nenhum fascículo cadastrado</div><p class="mb-0">Use “Novo fascículo” para criar o primeiro item.</p></div>';
                } else {
                    $sx .= '<div class="table-responsive"><table class="table table-hover align-middle mb-0">';
                    $sx .= '<thead class="table-light"><tr><th class="ps-4">Ano</th><th>Volume</th><th>Número</th><th>Local / tema</th><th>Trabalhos</th><th>Status</th><th scope="col">is_source_issue</th><th scope="col">is_source_issue_use</th><th class="text-end pe-4">Ações</th></tr></thead><tbody>';
                    foreach ($issues as $issue) {
                        $detail = trim((string)$issue['is_place']);
                        if (trim((string)$issue['is_thema']) !== '') $detail .= ($detail !== '' ? ' · ' : '').$issue['is_thema'];
                        $status = (int)$issue['is_visible'] === 1 ? '<span class="badge bg-success-subtle text-success">Visível</span>' : '<span class="badge bg-secondary-subtle text-secondary">Oculto</span>';
                        $grouped = isset($issue['is_source_issue_use']);
                        if ($grouped) {
                            $status = '<span class="badge" style="background-color:#ffe4c7;color:#8b3a00">Agrupado</span>';
                        }
                        $sx .= '<tr><td class="ps-4 fw-semibold">'.htmlspecialchars($issue['is_year'], ENT_QUOTES, 'UTF-8').'</td>';
                        $sx .= '<td>'.htmlspecialchars($issue['is_vol'], ENT_QUOTES, 'UTF-8').'</td><td>'.htmlspecialchars($issue['is_nr'], ENT_QUOTES, 'UTF-8').'</td>';
                        $sx .= '<td>'.htmlspecialchars($detail, ENT_QUOTES, 'UTF-8').'</td><td>'.(int)$issue['is_works'].'</td><td>'.$status.'</td>';
                        $sx .= '<td>'.esc((string)$issue['is_source_issue']).'</td>';
                        $sx .= '<td>'.esc((string)($issue['is_source_issue_use'] ?? 'NULL')).'</td>';
                        $issueId = (int)$issue['id_is'];
                        $sx .= '<td class="text-end pe-4"><div class="d-inline-flex flex-nowrap gap-2">';
                        $sx .= '<a class="btn btn-sm btn-outline-secondary" title="Ver trabalhos" aria-label="Ver trabalhos" href="'.esc(site_url('admin/issue/works/'.$issueId), 'attr').'">'.bsicone('list').'</a>';
                        $sx .= '<a class="btn btn-sm btn-outline-primary" title="Editar fascículo" aria-label="Editar fascículo" href="'.PATH.'admin/issue/edit/'.$issueId.'">'.bsicone('edit').'</a>';
                        if ($grouped && (int)$issue['is_works'] > 0) {
                            $joinUrl = site_url('admin/issue/works/'.$issueId) . '?join=1';
                            $sx .= '<a class="btn btn-sm btn-outline-warning" title="JOIN" aria-label="JOIN" href="'.esc($joinUrl, 'attr').'">'
                                . '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
                                . '<path d="M2 3h2l4 5m-6 5h2l4-5h6m-3-3 3 3-3 3"/></svg></a>';
                        }
                        $sx .= '</div></td></tr>';
                    }
                    $sx .= '</tbody></table></div>';
                }
                $sx .= '</div></div>';
            }
            $sx .= '</div>';
            return $sx;
        }

    private function issueWorksPage(\App\Models\Base\Issues $issues, int $id): string
    {
        $issue = $id > 0 ? $issues->find($id) : null;
        $back = site_url('admin/issue');
        if ($issue !== null) {
            $back .= '?source=' . (int)$issue['is_source'];
        }

        $html = '<div class="container py-4"><a href="' . esc($back, 'attr') . '">← Voltar aos fascículos</a>';
        $html .= '<h1 class="h3 mt-3 mb-3">Trabalhos do fascículo</h1>';
        if ($issue === null) {
            return $html . '<p>Fascículo não encontrado.</p></div>';
        }

        $source = (new \App\Models\Base\Sources())->find((int)$issue['is_source']);
        $html .= '<p class="text-secondary">' . esc($source['jnl_name'] ?? '') . ' · Fascículo #' . $id . '</p>';
        $rdfId = (int)$issue['is_source_issue'];
        $joining = service('request')->getGet('join') === '1';
        $targetRdf = (int)$issue['is_source_issue_use'];
        $previewKey = 'issue_join_' . $id;
        if ($joining && service('request')->is('post')) {
            $preview = session()->get($previewKey);
            $token = service('request')->getPost('join_token');
            if (!is_array($preview) || !is_string($token) || !hash_equals($preview['token'], $token)) {
                $html .= '<p class="alert alert-warning">A confirmação expirou. Confira a lista e tente novamente.</p>';
            } else {
                session()->remove($previewKey);
                try {
                    $result = (new \App\Models\Base\IssuesWorks())->transferIssueWorks($id, $preview['origin'], $preview['target'], $preview['links']);
                    return $html . '<div class="alert alert-success"><p>' . $result['moved']
                        . ' vínculo(s) transferido(s). ' . $result['overwritten'] . ' vínculo(s) duplicado(s) sobrescrito(s). '
                        . $result['rdf_updated'] . ' relação(ões) RDF atualizada(s).</p><ul class="mb-0">'
                        . '<li>Fascículo de origem (RDF ' . $preview['origin'] . '): ' . $result['origin'] . ' trabalho(s)</li>'
                        . '<li>Fascículo de destino (RDF ' . $preview['target'] . '): ' . $result['target'] . ' trabalho(s)</li>'
                        . '</ul></div></div>';
                } catch (\DomainException $e) {
                    $html .= '<p class="alert alert-warning">' . esc($e->getMessage()) . '</p>';
                }
            }
        }
        if ($joining) {
            $html .= '<div class="alert alert-warning"><strong>Prévia do JOIN</strong><br>'
                . 'Origem: ' . $rdfId . ' · Destino: ' . $targetRdf . '</div>';
        }
        if ($rdfId <= 0) {
            return $html . '<p>Este fascículo ainda não tem identificador RDF.</p></div>';
        }

        $works = (new \App\Models\Base\IssuesWorks())
            ->select("id_siw, siw_work_rdf AS ID, COALESCE(NULLIF(TRIM(siw_title), ''), dataset.TITLE) AS TITLE", false)
            ->join('brapci_elastic.dataset', 'dataset.ID = siw_work_rdf', 'left')
            ->where('siw_issue', $rdfId)
            ->orderBy('id_siw', 'ASC')
            ->findAll();
        if ($works === []) {
            return $html . '<p>Nenhum trabalho vinculado a este fascículo.</p></div>';
        }

        if ($joining) {
            $html .= '<h2 class="h5">' . count($works) . ' trabalho(s) a transferir</h2>';
        }
        $html .= '<ul class="list-group">';
        $links = [];
        foreach ($works as $work) {
            $workId = (int)$work['ID'];
            $links[(int)$work['id_siw']] = $workId;
            $title = trim((string)($work['TITLE'] ?? ''));
            $url = site_url('admin/v/' . $workId);
            $html .= '<li class="list-group-item"><a href="' . esc($url, 'attr') . '">'
                . esc($title !== '' ? $title : 'Trabalho #' . $workId) . '</a></li>';
        }
        $html .= '</ul>';
        if ($joining && $targetRdf > 0 && $targetRdf !== $rdfId) {
            $target = $issues->where('is_source_issue', $targetRdf)->findAll(2);
            if (count($target) === 1) {
                $token = bin2hex(random_bytes(32));
                session()->set($previewKey, ['token' => $token, 'origin' => $rdfId, 'target' => $targetRdf, 'links' => $links]);
                $action = site_url('admin/issue/works/' . $id) . '?join=1';
                $html .= '<form class="mt-3" method="post" action="' . esc($action, 'attr') . '">'
                    . csrf_field() . '<input type="hidden" name="join_token" value="' . esc($token, 'attr') . '">'
                    . '<button type="submit" class="btn btn-warning">Confirmar transferência</button></form>';
            } else {
                $html .= '<p class="alert alert-warning mt-3">O fascículo de destino precisa existir e ser único.</p>';
            }
        }
        return $html . '</div>';
    }

    function reports()
        {
            $sx = h(lang('brapci.reports'),5);
            $sx .= '<ul>';
            $opt = array('catalog_manutention');
            foreach($opt as $id=>$type)
            {
                $link = '<a href="'.PATH.'/admin/reports/'.$type.'">';
                $linka = '</a>';
                $sx .= '<li>'.$link.lang('brapci.'.$type).$linka.'</li>';
            }
            $sx .= '</ul>';
            return $sx;
        }

    function benancib_admin()
    {
        $m['#' . 'benancib.admin.statistics'] =  '';
        $m[PATH . '/admin/statistics'] =  lang('benancib.statistics_make');
        $sx = menu($m);
        return $sx;
    }

    function menu()
    {
        $m["#ElasticSearch"] =  "";
        $m[PATH.'elasticsearch'] =  lang("brapci.elasticsearch");

        $m["#FIND"] =  "";
        $m[PATH . 'admin/find'] =  lang('brapci.find');

        $m["#Manegement"] =  "";
        $m[PATH . 'admin/manegement'] =  lang('brapci.manegement');
        $m[PATH . 'admin/vc'] =  bsicone('vc',32).' '.lang('brapci.vc');

        $m["#Sources"] =  "";
        $m[PATH . 'admin/source'] =  lang('brapci.sources');
        $m[PATH . 'admin/issue'] =  lang('brapci.issue');
        $m[PATH . 'admin/issue_work'] =  lang('brapci.issue_work');
        $m[PATH . '/socials'] =  lang('brapci.Socials');
        $m['#RDF'] =  lang('brapci.rdf');
        $m[PATH .  '/rdf'] =  lang('brapci.rdf');

        $m['#BUGS'] =  lang('brapci.Bugs');
        $m[PATH .  '/admin/bugs'] =  lang('brapci.Bugs');
        $m[PATH .  '/admin/cache'] =  lang('brapci.Cache');

        $m['#EVENT_CARDS'] =  lang('brapci.event_cards');
        $m[PATH .  '/admin/events'] =  lang('brapci.event_cards');

        $m['#OAUTH2'] =  lang('brapci.event_cards');
        $m[PATH .  '/admin/oauth2'] =  lang('brapci.oauth2');

        $m['#QUALIS'] =  lang('brapci.qualis');
        $m[PATH .  '/admin/qualis'] =  lang('brapci.qualis');

        $m['#EXPORT'] =  lang('brapci.export');
        $m[PATH .  'admin/export'] =  lang('brapci.export');

        $m['#CONFIG'] =  lang('brapci.Email');
        $m[PATH .  'admin/email'] =  lang('brapci.Email');
        $sx = menu($m);
        return $sx;
    }

    function pdf($d1,$d2,$d3)
        {
            $sx = '';

            switch($d1)
                {
                    case 'harvesting':
                        if ($d2 == '') {
                            $d2 = '999999';
                        }

                        $Elastic = new \App\Models\ElasticSearch\Register();
                        $sx .= h("OFFSET:".$d2,4);

                        $dt = $Elastic
                            ->select("ID")
                            ->where('PDF',0)
                            ->where('ID < '.$d2)
                            ->where('(CLASS = "Article" or CLASS="Proceeding")')
                            ->orderby("ID DESC")
                            ->findAll(1);

                        $sx .= '<br>';
                        $sx .= '<br>';
                        $sx .= '<br>';
                        if (isset($dt[0]))
                            {
                                $sx .= '<DIV>ID: ' . $dt[0]['ID'] . '</DIV>';
                            }


                        foreach($dt as $id=>$line)
                            {
                            $url = 'https://cip.brapci.inf.br//download/'.$line['ID'];
                            $sx .= '<iframe src="'.$url.'" style="width: 100%; height:300px"></iframe>';
                            $offset = $line['ID'];
                            }
                        if (count($dt) > 0)
                            {
                                $sx .= metarefresh(PATH . 'admin/pdf/harvesting/' . $offset, 5);
                            } else {
                                $sx .= h("FIM DA COLETA");
                            }

                }
            return bs(bsc($sx,12));
        }
}
