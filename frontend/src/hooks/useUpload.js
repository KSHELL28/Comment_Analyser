import { useMutation, useQueryClient } from '@tanstack/react-query';
import { uploadCSV } from '../services/api';

export function useUpload() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (file) => uploadCSV(file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['posts'] });
    },
  });
}
