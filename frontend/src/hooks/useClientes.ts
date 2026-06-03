import queryClient from "@/lib/queryClient";

export const useClientes = () => {
  return queryClient.useQuery(["clientes"], async () => {
    const { default: api } = await import("@/lib/api");
    const { data } = await api.get("/clientes");
    return data.data;
  });
};

export const useCreateCliente = () => {
  return queryClient.useMutation(
    async (payload: any) => {
      const { default: api } = await import("@/lib/api");
      const { data } = await api.post("/clientes", payload);
      return data.data;
    },
    {
      onSuccess: () => queryClient.invalidateQueries(["clientes"]),
    }
  );
};
