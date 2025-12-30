import json
import os

class Agent:
    def __init__(self):
        self.setup_tools()
        self.messages=[
            {"role": "system", "content":"Eres un asistente útil que habla español y eres muy conciso con tus respuestas"}
        ]

    def setup_tools(self):
        self.tools = [
            {
                "type": "function",
                "name": "list_files_in_dir",
                "description": "Lista los archivos que existen en un directorio (por defecto el directorio actual).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "directory": {
                            "type": "string",
                            "description": "El directorio del cual listar los archivos. Si no se proporciona, se usará el directorio actual."
                        }
                    },
                    "required": []
                }
            },
            {
                "type": "function",
                "name": "read_file",
                "description": "Lee el contenido de un archivo en una ruta específicada.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "La ruta del archivo a leer."
                        }
                    },
                    "required": ["file_path"]
                }
            },
            {
                "type": "function",
                "name": "edit_file",
                "description": "Edita el contenido de un archivo reemplazando prev_content por new_content. Crea el archivo si no existe.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "La ruta del archivo a editar o crear."
                        },
                        "prev_content": {
                            "type": "string",
                            "description": "El contenido previo que se espera encontrar en el archivo antes de editarlo. Si no se encuentra, no se realizará la edición. Si se está creando un nuevo archivo, este campo puede estar vacío."
                        },
                        "new_content": {
                            "type": "string",
                            "description": "El nuevo contenido que se escribirá en el archivo."
                        }
                    },
                    "required": ["file_path", "new_content"]
                }
            }
        ]

    def list_files_in_dir(self, directory="."):
        print("Herramienta llamada: list_files_in_dir")
        try:
            files = os.listdir(directory)
            return {"files": files}
        except Exception as e:
            return str(e)

    # Herramienta: Leer archivos    
    def read_file(self, file_path):
        print("Herramienta llamada: read_file")
        try:
            with open(file_path, encoding='utf-8', mode='r') as file:
                return file.read()
        except Exception as e:
            return str(e)
    
    # Herramienta: Editar archivos 
    def edit_file(self, file_path, prev_content ,new_content):
        print("Herramienta llamada: edit_file")
        try:
            existed = os.path.exists(file_path)
            if existed and prev_content:
                content = self.read_file(file_path)

                if prev_content not in content:
                    return f"Texto {prev_content} no encontrado en el archivo."

                content = content.replace(prev_content, new_content)

            else:
                # Crear o sobrescribir el archivo
                dir_name = os.path.dirname(file_path)
                if dir_name:
                    os.makedirs(dir_name, exist_ok=True)
                
                content = new_content
            
            with open(file_path, encoding='utf-8', mode='w') as file:
                file.write(content)
            
            action = "Editado" if existed and prev_content else "Creado"
            return f"Archivo {action} exitosamente: {file_path}"
        except Exception as e:
            return str(e)
        
    def process_response(self, response):
        self.messages += response.output

        for output in response.output:
            if output.type == "function_call":
                function_name = output.name
                function_args = json.loads(output.arguments)

                if function_name == "list_files_in_dir":
                    result = self.list_files_in_dir(**function_args)
                elif function_name == "read_file":
                    result = self.read_file(**function_args)
                elif function_name == "edit_file":
                    result = self.edit_file(**function_args)

                # Agregar a la memoria la respuesta del llamado
                self.messages.append({
                    "type": "function_call_output",
                    "call_id": output.call_id,
                    "output": json.dumps({
                        "files": result
                    })
                })

                return True
            elif output.type == "message":
                reply = "\n".join(part.text for part in output.content)
                print("Agente:", reply)
        
        return False