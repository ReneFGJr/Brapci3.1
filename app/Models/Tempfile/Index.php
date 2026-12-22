<?php

namespace App\Models\Tempfile;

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
    protected $allowedFields    = [];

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

    function upload($d1, $d2, $d3)
    {
        $RSP = [];
        $uploadedFile = $_FILES['file'] ?? null;

        // Accept both the standard multipart shape and file[file].
        if (isset($uploadedFile['file']) && is_array($uploadedFile['file'])) {
            $uploadedFile = $uploadedFile['file'];
        }

        $uploadError = (int) ($uploadedFile['error'] ?? UPLOAD_ERR_NO_FILE);
        if (is_array($uploadedFile) && $uploadError === UPLOAD_ERR_OK) {
            // Obtém informações do arquivo
            $fileTmpPath = $uploadedFile['tmp_name'];
            $fileName = $uploadedFile['name'];
            $fileSize = $uploadedFile['size'];
            $fileType = $uploadedFile['type'];
            $fileNameCmps = explode(".", $fileName);
            $fileExtension = strtolower(end($fileNameCmps));
            $fileNameO = md5_file($fileTmpPath) . '.' . $fileExtension;

            // Define o diretório de destino
            $d1 = strtolower($d1);
            $d1 = troca($d1,' ','_');
            $uploadFileDir = '../.tmp/'.$d1.'/';
            dircheck($uploadFileDir);
            $dest_path = $uploadFileDir . $fileNameO;

            // Verifica se o diretório de upload existe, caso contrário, cria o diretório
            if (!is_dir($uploadFileDir)) {
                mkdir($uploadFileDir, 0777, true);
            }

            // Move o arquivo do local temporário para o destino final
            if (move_uploaded_file($fileTmpPath, $dest_path)) {
                $RSP['message'] = 'Arquivo enviado com sucesso.';
                $RSP['status'] = '200';
                $RSP['fileO'] = $fileNameO;
                $RSP['file'] = $fileName;
                $RSP['action'] = $d1;
                $RSP['dest'] = $dest_path;
            } else {
                $RSP['message'] = 'Houve um erro ao mover o arquivo para o diretório de upload.';
                $RSP['status'] = '500';
            }
        } else {
            $RSP['message'] = $this->uploadErrorMessage($uploadError);
            $RSP['uploadError'] = $uploadError;
            $RSP['uploadErrorMessage'] = $this->uploadErrorMessage($uploadError);
            $RSP['post'] = $_POST;
            $RSP['file'] = $_FILES;
            $RSP['status'] = '500';
        }
        return $RSP;
    }

    private function uploadErrorMessage(int $error): string
    {
        return match ($error) {
            UPLOAD_ERR_OK => 'Upload concluído sem erro.',
            UPLOAD_ERR_INI_SIZE => 'O arquivo excede o limite upload_max_filesize do servidor.',
            UPLOAD_ERR_FORM_SIZE => 'O arquivo excede o limite MAX_FILE_SIZE do formulário.',
            UPLOAD_ERR_PARTIAL => 'O arquivo foi enviado apenas parcialmente.',
            UPLOAD_ERR_NO_FILE => 'Nenhum arquivo foi recebido pelo servidor.',
            UPLOAD_ERR_NO_TMP_DIR => 'A pasta temporária do servidor não está disponível.',
            UPLOAD_ERR_CANT_WRITE => 'O servidor não conseguiu gravar o arquivo temporário.',
            UPLOAD_ERR_EXTENSION => 'Uma extensão do PHP interrompeu o upload.',
            default => 'Erro de upload desconhecido.',
        };
    }
}
